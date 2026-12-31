"""Independent CPU inference for AST AudioSet and YuNet. No Python from model directories."""

import os, json, subprocess, math
from pathlib import Path
from functools import lru_cache

os.environ["OPENBLAS_NUM_THREADS"] = "4"
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

ROOT = Path(__file__).resolve().parent
BASE = Path(os.environ["LOCALAPPDATA"])
import settings

MODEL = settings.model_root()
FACE = "face_detection_yunet_2023mar.onnx"


def paths():
    import modelcheck
    ast = next(
        (
            x
            for x in (MODEL / "ast", BASE / "Klipper/models/ast")
            if (all(modelcheck.valid(x/f,"ast") for k,f in modelcheck.WEIGHTS if k=="ast") if x==MODEL/"ast" else all(modelcheck.external(x/f) for f in ("model.safetensors","config.json")))
        ),
        None,
    )
    face = next(
        (
            x
            for x in (
                MODEL / FACE,
                BASE / "Klipper/models" / FACE,
                Path.home() / "Downloads/Клиппер/app/models" / FACE,
            )
            if (modelcheck.valid(x,"face") if x.parent==MODEL else modelcheck.external(x))
        ),
        None,
    )
    return ast, face


def media(path, start, duration, *args):
    return [
        str(ROOT / "ffmpeg.exe"),
        "-nostdin",
        "-v",
        "error",
        "-ss",
        str(start),
        "-i",
        str(path),
        "-t",
        str(duration),
        *args,
        "pipe:1",
    ]


@lru_cache(maxsize=1)
def weights(folder):
    with (folder / "model.safetensors").open("rb") as f:
        n = int.from_bytes(f.read(8), "little")
        if not 0 < n < 2000000:
            raise ValueError("Invalid model header")
        meta = json.loads(f.read(n))
        w = {}
        for name, d in meta.items():
            if name == "__metadata__":
                continue
            i, j = d["data_offsets"]
            if i < 0 or j - i > 32000000 or j <= i:
                raise ValueError("Invalid tensor")
            f.seek(8 + n + i)
            w[name.removeprefix("audio_spectrogram_transformer.")] = (
                np.frombuffer(f.read(j - i), {"F16": "<f2", "F32": "<f4"}[d["dtype"]])
                .reshape(d["shape"])
                .astype("f")
            )
    labels = json.loads((folder / "config.json").read_text("utf8"))["id2label"]
    return w, labels


def logmel(samples):
    x = sliding_window_view(np.pad(samples, (0, max(0, 400 - len(samples)))), 400)[
        ::160
    ][:1024].copy()
    x -= x.mean(1, keepdims=True)
    x[:, 1:] -= 0.97 * x[:, :-1].copy()
    x[:, 0] *= 0.03
    spec = np.abs(np.fft.rfft(x * np.hanning(400).astype("f"), 512)) ** 2
    hz = np.arange(257) * 16000 / 512
    mel = np.log1p(hz / 700)
    points = np.linspace(np.log1p(20 / 700), mel[-1], 130)
    filters = np.maximum(
        0, 1 - np.abs(mel[:, None] - points[None, 1:-1]) / (points[1] - points[0])
    )
    out = np.zeros((1024, 128), "f")
    out[: len(x)] = np.log(np.maximum(spec @ filters.astype("f"), 1.1920929e-7))
    return (out + 4.2677393) / 9.1379948


def classify(samples, folder):
    w, labels = weights(folder)

    def norm(x, p):
        d = x - x.mean(-1, keepdims=True)
        return (
            d / np.sqrt((d * d).mean(-1, keepdims=True) + 1e-12) * w[p + ".weight"]
            + w[p + ".bias"]
        )

    def fc(x, p):
        return x @ w[p + ".weight"].reshape(len(w[p + ".bias"]), -1).T + w[p + ".bias"]

    patches = sliding_window_view(logmel(samples).T, (16, 16))[::10, ::10].reshape(
        -1, 256
    )
    x = fc(patches, "embeddings.patch_embeddings.projection")
    x = (
        np.vstack(
            (w["embeddings.cls_token"][0], w["embeddings.distillation_token"][0], x)
        )
        + w["embeddings.position_embeddings"][0]
    )
    for layer in range(12):
        p = f"encoder.layer.{layer}."
        z = norm(x, p + "layernorm_before")
        q, k, v = [
            fc(z, p + "attention.attention." + key)
            .reshape(len(x), 12, 64)
            .transpose(1, 0, 2)
            for key in ("query", "key", "value")
        ]
        a = q @ k.transpose(0, 2, 1)
        a -= a.max(-1, keepdims=True)
        a *= 0.125
        np.exp(a, out=a)
        a /= a.sum(-1, keepdims=True)
        x += fc(
            (a @ v).transpose(1, 0, 2).reshape(len(x), 768),
            p + "attention.output.dense",
        )
        z = fc(norm(x, p + "layernorm_after"), p + "intermediate.dense")
        z *= 0.5 * (1 + np.tanh(0.79788456 * z * (1 + 0.044715 * z * z)))
        x += fc(z, p + "output.dense")
    logits = fc(
        norm(norm(x[:2], "layernorm").mean(0), "classifier.layernorm"),
        "classifier.dense",
    )
    return {labels[str(i)]: float(v) for i, v in enumerate(1 / (1 + np.exp(-logits)))}


GROUPS = {
    "laugh": ["Laughter", "Giggle", "Chuckle, chortle", "Belly laugh", "Baby laughter"],
    "shout": ["Shout", "Screaming", "Children shouting", "Yell"],
    "shot": ["Gunshot, gunfire", "Machine gun", "Explosion"],
    "hit": ["Thump, thud", "Punch, smack", "Slap, smack", "Bang"],
    "game": ["Gunshot, gunfire", "Machine gun", "Explosion", "Boom", "Bang"],
}


def detect_events(path, start, end, options, candidates):
    folder, _ = paths()
    enabled = [g for g in GROUPS if options.get(g)]
    if not enabled:
        return []
    if not folder:
        raise ValueError("AST model missing. Disable sound recognition or install AST.")
    # Cover short recordings continuously, optionally scan the entire recording.
    windows = []

    def include(t):
        pos = min(max(start, t - 5), max(start, end - 10))
        if all(abs(pos - p) > 4 for p in windows):
            windows.append(pos)

    if options.get("deep") or end - start <= 90:
        for i in range(math.ceil((end - start) / 9)):
            include(start + i * 9 + 5)
    else:
        cap = min(36, max(6, options["limit"] * 3))
        for _, t, _ in sorted(candidates, reverse=True):
            include(t)
            if len(windows) >= cap:
                break
        for t in np.linspace(start, end, cap):
            if len(windows) >= cap:
                break
            include(t)
    out = []
    for index, offset in enumerate(sorted(windows)):
        progress = options.get("progress")
        if progress and progress(index + 1, len(windows)):
            break
        data = subprocess.run(
            media(
                path,
                offset,
                min(10, end - offset),
                "-vn",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-f",
                "f32le",
            ),
            stdout=subprocess.PIPE,
            creationflags=0x08000000,
        ).stdout
        if not data:
            continue
        samples = np.frombuffer(data, "<f")
        if np.max(np.abs(samples)) < 0.003:
            continue
        probs = classify(samples, folder)
        for group in enabled:
            prob = max(probs.get(key, 0) for key in GROUPS[group])
            if prob < options.get("threshold", 0.12):
                continue
            center = offset + len(samples) / 32000
            near = [x for x in candidates if offset <= x[1] < offset + 10]
            if near:
                center = max(near)[1]
            score = (280 + 100 * prob) * float(options[group])
            if group == "game":
                raw = subprocess.run(
                    media(
                        path,
                        max(start, center - 2),
                        4,
                        "-an",
                        "-vf",
                        "fps=3,scale=96:54,format=gray",
                        "-f",
                        "rawvideo",
                    ),
                    stdout=subprocess.PIPE,
                    creationflags=0x08000000,
                ).stdout
                frames = np.frombuffer(raw, "u1").reshape(-1, 54, 96)
                if (
                    len(frames) < 2
                    or np.abs(np.diff(frames.astype("f"), axis=0)).mean() < 5
                ):
                    continue
            out.append((score, center, group + " · " + str(round(100 * prob)) + "%"))
    return out


@lru_cache(maxsize=1)
def yunet(model):
    import onnxruntime as ort

    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 3
    return ort.InferenceSession(str(model), opt, providers=["CPUExecutionProvider"])


def locate(frame, session, all_boxes=False):
    inp = np.ascontiguousarray(frame.transpose(2, 0, 1)[None], dtype="f")
    output = session.run(None, {"input": inp})
    boxes = []
    for i, stride in enumerate((8, 16, 32)):
        conf = np.sqrt(
            np.clip(output[i][0, :, 0], 0, 1) * np.clip(output[i + 3][0, :, 0], 0, 1)
        )
        for idx in np.where(conf > 0.73)[0]:
            dy, dx = divmod(int(idx), 640 // stride)
            x, y, w, h = output[i + 6][0, idx]
            boxes.append(
                (
                    float(conf[idx]) * math.exp(float(w + h) / 2) * stride,
                    float((dx + x) * stride),
                    float((dy + y) * stride),
                )
            )
    if all_boxes:
        return boxes
    return max(boxes) if boxes else None


def focus(path, start, end, sw, sh, ratio):
    _, model = paths()
    if not model:
        raise ValueError("YuNet model missing")
    session = yunet(model)
    sw, sh = float(sw), float(sh)
    scale = 640 / max(sw, sh)
    w, h = sw * scale, sh * scale
    length = max(0.1, end - start)
    interval = max(0.35, length / 18)
    args = media(
        path,
        start,
        length,
        "-vf",
        f"fps=1/{interval}:round=up,scale=640:640:force_original_aspect_ratio=decrease,pad=640:640:(ow-iw)/2:(oh-ih)/2,format=bgr24",
        "-an",
        "-frames:v",
        "18",
        "-f",
        "rawvideo",
    )
    frames = np.frombuffer(
        subprocess.check_output(args, creationflags=0x08000000), "u1"
    ).reshape(-1, 640, 640, 3)
    found = [box for frame in frames if (box := locate(frame, session))]
    if not found:
        return None
    _, x, y = np.median(found, axis=0)

    def shift(pos, size, visible):
        if visible >= size - 0.5:
            return 50
        return round(
            float(
                np.clip((pos - (640 - size) / 2 - visible / 2) / (size - visible), 0, 1)
            )
            * 100
        )

    return [shift(x, w, h * ratio), shift(y, h, w / ratio), len(found)]
