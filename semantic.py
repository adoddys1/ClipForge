"""Read-only, CPU inference for CLIP ViT-B/32 and multilingual E5-small."""

import json, math, subprocess, threading, re
from functools import lru_cache
import os

os.environ["OPENBLAS_NUM_THREADS"] = "4"
import numpy as np
from tokenizers import Tokenizer
import perception

guard = threading.RLock()


def path(name):
    import modelcheck
    for base in (perception.MODEL, perception.BASE / "Klipper" / "models"):
        folder = base / name
        if all(
            (modelcheck.valid(folder/f,name) if base==perception.MODEL else modelcheck.external(folder/f))
            for f in ("model.safetensors", "config.json", "tokenizer.json")
        ):
            return folder


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)


def attention(q, k, v, heads, causal=False):
    n, d = q.shape

    def split(t):
        return t.reshape(n, heads, -1).transpose(1, 0, 2)

    att = (split(q) @ split(k).transpose(0, 2, 1)) / math.sqrt(d // heads)
    if causal:
        att -= np.triu(np.full((n, n), 1e4, dtype="f"), 1)
    att = np.exp(att - att.max(-1, keepdims=True))
    return (
        ((att / att.sum(-1, keepdims=True)) @ split(v)).transpose(1, 0, 2).reshape(n, d)
    )


class Encoder:
    def __init__(self, name):
        folder = path(name)
        if not folder:
            raise ValueError(f"{name.upper()} model missing")
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=77 if name == "clip" else 256)
        self.tokenizer.no_padding()
        file = folder / "model.safetensors"
        with file.open("rb") as f:
            n = int.from_bytes(f.read(8), "little")
            if not 0 < n < 2000000:
                raise ValueError("Invalid tensor header")
            entries = json.loads(f.read(n))
        self.w = {}
        data = np.memmap(file, dtype="u1", mode="r")
        for key, d in entries.items():
            if key == "__metadata__":
                continue
            a, b = d["data_offsets"]
            dt = {"F16": "<f2", "F32": "<f4", "I64": "<i8"}[d["dtype"]]
            if not (0 <= a < b <= len(data) - 8 - n):
                raise ValueError("Invalid offsets")
            w = data[n + 8 + a : n + 8 + b].view(dt).reshape(d["shape"])
            self.w[key] = w if w.size > 15_000_000 else w.astype("f")

    def norm(self, x, k, eps=1e-5):
        d = x - x.mean(-1, keepdims=True)
        return (
            d / np.sqrt((d * d).mean(-1, keepdims=True) + eps) * self.w[k + ".weight"]
            + self.w[k + ".bias"]
        )

    def fc(self, x, p):
        return x @ self.w[p + ".weight"].T + self.w[p + ".bias"]

    def sentence(self, text):
        ids = self.tokenizer.encode(text).ids
        x = self.w["embeddings.word_embeddings.weight"][ids].astype("f")
        x += (
            self.w["embeddings.position_embeddings.weight"][: len(ids)]
            + self.w["embeddings.token_type_embeddings.weight"][0]
        )
        x = self.norm(x, "embeddings.LayerNorm", 1e-12)
        for i in range(12):
            p = f"encoder.layer.{i}."
            a = attention(
                *(
                    self.fc(x, p + "attention.self." + k)
                    for k in ("query", "key", "value")
                ),
                12,
            )
            x = self.norm(
                x + self.fc(a, p + "attention.output.dense"),
                p + "attention.output.LayerNorm",
                1e-12,
            )
            z = self.fc(x, p + "intermediate.dense")
            z = 0.5 * z * (1 + np.tanh(0.79788456 * (z + 0.044715 * z**3)))
            x = self.norm(
                x + self.fc(z, p + "output.dense"), p + "output.LayerNorm", 1e-12
            )
        return unit(x.mean(0))

    def clip(self, item):
        text = isinstance(item, str)
        w = self.w
        if text:
            ids = self.tokenizer.encode(item).ids
            x = w["text_model.embeddings.token_embedding.weight"][ids].astype("f")
            x += w["text_model.embeddings.position_embedding.weight"][: len(ids)]
        else:
            rgb = (
                item.astype("f") / 255
                - np.array([0.48145466, 0.4578275, 0.40821073], "f")
            ) / np.array([0.26862954, 0.26130258, 0.27577711], "f")
            patches = (
                rgb.reshape(7, 32, 7, 32, 3).transpose(0, 2, 4, 1, 3).reshape(49, -1)
            )
            x = (
                patches
                @ w["vision_model.embeddings.patch_embedding.weight"].reshape(768, -1).T
            )
            x = np.vstack((w["vision_model.embeddings.class_embedding"], x))
            x = self.norm(
                x + w["vision_model.embeddings.position_embedding.weight"],
                "vision_model.pre_layrnorm",
            )
        for i in range(12):
            p = ("text" if text else "vision") + f"_model.encoder.layers.{i}."
            z = self.norm(x, p + "layer_norm1")
            a = attention(
                *(self.fc(z, p + "self_attn." + k + "_proj") for k in ("q", "k", "v")),
                8 if text else 12,
                text,
            )
            x += self.fc(a, p + "self_attn.out_proj")
            z = self.fc(self.norm(x, p + "layer_norm2"), p + "mlp.fc1")
            x += self.fc(z / (1 + np.exp(np.clip(-1.702 * z, -75, 75))), p + "mlp.fc2")
        if text:
            return unit(
                self.norm(x[-1], "text_model.final_layer_norm")
                @ w["text_projection.weight"].T
            )
        return unit(
            self.norm(x[0], "vision_model.post_layernorm")
            @ w["visual_projection.weight"].T
        )


@lru_cache(maxsize=2)
def model(name):
    return Encoder(name)


@lru_cache(maxsize=1200)
def vector(text):
    return model("clip").clip(text)


@lru_cache(maxsize=6000)
def sentence(text):
    return model("e5").sentence(text)


def release():
    with guard:
        model.cache_clear()
        vector.cache_clear()
        sentence.cache_clear()


def frames(source, start, end, step):
    cmd = perception.media(
        source,
        start,
        end - start,
        "-an",
        "-vf",
        f"fps=1/{step}:round=up,scale=224:224:force_original_aspect_ratio=increase:flags=bicubic,crop=224:224",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
    )
    with subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=0x08000000
    ) as proc:
        try:
            j = 0
            while True:
                blob = proc.stdout.read(224 * 224 * 3)
                if len(blob) != 224 * 224 * 3:
                    break
                yield (
                    min(end - 0.001, start + step * (j + 0.5)),
                    np.frombuffer(blob, "u1").reshape(224, 224, 3),
                )
                j += 1
        finally:
            if proc.poll() is None:
                proc.terminate()


def progress(opts, j, n):
    if opts.get("progress") and (j % 4 == 0 or j == n):
        opts["progress"](j, n)


VISUAL = {
    "погон": "a car chase at high speed",
    "взрыв": "an explosion with fire and smoke",
    "пожар": "a large fire",
    "поцелу": "two people kissing",
    "драк": "a fight between two people",
    "авари": "a car crash",
    "смех": "a laughing person",
    "крик": "a screaming person",
    "выстрел": "a gunfight",
    "машин": "a car",
    "пляж": "beach by the sea",
    "собак": "a dog",
    "кошк": "a cat",
    "кот": "a cat",
    "город": "city buildings",
    "танц": "people dancing",
    "закат": "a sunset",
    "лес": "a forest",
    "казино": "slot machines and casino betting",
    "красн": "a red image",
    "син": "a blue image",
    "бел": "a white image",
}


def prompt(s):
    phrases = [v for k, v in VISUAL.items() if k in s.casefold()]
    return ", ".join(phrases) or s


def rank(source, start, end, o, lines):
    q = o.get("keywords", "").strip()
    if not q:
        raise ValueError("Enter a search phrase")
    hits = []
    cache = o.get("_features11", {})
    with guard:
        if o["mode"] in cache:
            is_text = o["mode"] == "e5"
            query = sentence("query: " + q) if is_text else vector(prompt(q))
            hits = [(float(v @ query), at, title if is_text else "CLIP · " + q[:50], v)
                    for _, at, title, v in cache[o["mode"]]]
            progress(o, 1, 1)
        elif o["mode"] == "e5":
            chunks = []
            for row in sorted(lines):
                if not start <= row[0] < end:
                    continue
                if (
                    not chunks
                    or row[0] - chunks[-1][0] > 5
                    or row[0] - chunks[-1][1] > 1.2
                ):
                    chunks.append(list(row))
                else:
                    chunks[-1][1] = row[1]
                    chunks[-1][2] += " " + row[2]
            if not chunks:
                raise ValueError("Transcribe or load SRT first")
            query = sentence("query: " + q)
            for i, (a, b, t) in enumerate(chunks):
                v = sentence("passage: " + t)
                hits.append((float(v @ query), (a + b) / 2, "E5 · " + t[:65], v))
                progress(o, i + 1, len(chunks))
        else:
            query = vector(prompt(q))
            step = max(0.5, float(o.get("step", 5)))
            for i, (t, rgb) in enumerate(frames(source, start, end, step)):
                v = model("clip").clip(rgb)
                hits.append((float(v @ query), t, "CLIP · " + q[:50], v))
                progress(o, i + 1, math.ceil((end - start) / step))
        cache.setdefault(o["mode"], hits)
    selected = []
    avoid = o.get("exclude", [])
    for score, at, title, v in sorted(hits, key=lambda h: -h[0]):
        length = min(end - start, o["seconds"])
        s = max(start, min(end - length, at - length * o.get("before", 0.58)))
        e = min(end, s + length)
        if any(min(e, b) > max(s, a) for a, b, *_ in avoid):
            continue
        if any(
            min(e, b) > max(s, a)
            or abs(a - s) < o.get("gap", 0)
            or (float(v @ x) > 0.992 and o.get("unique", True))
            for a, b, _, x in selected
        ):
            continue
        selected.append((s, e, title + f" · {score:.3f}", v))
        if len(selected) >= o["limit"]:
            break
    return [[round(a, 3), round(b, 3), label] for a, b, label, _ in selected]


def gambling(source, s, e, lines):
    if any(
        b > s
        and a < e
        and re.search(
            r"казино|букмекер|слот(?:ы|ах|ов)|рулетк|ставк[аиу]|casino|slot machine|sports betting",
            t,
            re.I,
        )
        for a, b, t in lines
    ):
        return True
    if not path("clip"):
        return False
    with guard:
        refs = [
            vector(t)
            for t in [
                "a gambling website with casino slots",
                "a roulette wheel and poker chips",
                "a sports betting website with odds",
                "a computer video game",
                "a movie scene",
                "a person speaking to camera",
                "a sports event",
            ]
        ]
        for _, frame in frames(source, s, e, max(0.5, (e - s) / 3)):
            sims = np.asarray(refs) @ model("clip").clip(frame)
            if sims[:3].max() > max(0.225, sims[3:].max() + 0.02):
                return True
    return False
