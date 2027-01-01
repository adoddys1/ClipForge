"""Local speech and clip search. Never load code from model folders."""

import math, os, statistics, subprocess, threading, tempfile
from pathlib import Path
from array import array

from functools import lru_cache

ROOT = Path(__file__).resolve().parent
ffmpeg = ROOT / "ffmpeg.exe"
local = Path(os.environ["LOCALAPPDATA"])
import settings

models = [
    settings.model_root() / "whisper-large-v3-turbo",
    local / "Klipper/models/whisper-large-v3-turbo",
]
lock = threading.Lock()


def valid(folder):
    import modelcheck
    if folder in (small_path,settings.model_root()/"whisper-large-v3-turbo"):
        name="small" if folder==small_path else "speech"
        return all(modelcheck.valid(folder/f,name) for k,f in modelcheck.WEIGHTS if k==name)
    return all(
        modelcheck.external(folder/f) for f in ("model.bin", "config.json", "tokenizer.json")
    )


device_mode = "auto"
device_used = "—"
small = False
low_memory = False
small_path = settings.model_root() / "whisper-small"


def model_dir():
    if small and valid(small_path):
        return small_path
    return next((p for p in models if valid(p)), None)


@lru_cache(maxsize=1)
def _load(folder, device="cpu"):
    os.environ["HF_HUB_OFFLINE"] = "1"
    from faster_whisper import WhisperModel

    return WhisperModel(
        str(folder),
        device=device,
        compute_type="int8_float16" if device == "cuda" else "int8",
        cpu_threads=min(6, os.cpu_count() or 2),
        local_files_only=True,
    )


def transcribe(path, start, end, lang):
    import acceleration

    global device_used
    if device_mode != "cpu" and acceleration.enable():
        try:
            result = _transcribe(path, start, end, lang, "cuda")
            device_used = "NVIDIA CUDA"
            return result
        except (RuntimeError, OSError, MemoryError):
            _load.cache_clear()
    device_used = "CPU"
    return _transcribe(path, start, end, lang, "cpu")


def _transcribe(path, start, end, lang, device):
    folder = model_dir()
    if not folder:
        raise ValueError("Select a faster-whisper model in Subtitles.")
    with lock, tempfile.TemporaryDirectory() as temp:
        wav = Path(temp) / "audio.wav"
        proc = subprocess.run(
            [
                str(ffmpeg),
                "-v",
                "error",
                "-nostdin",
                "-ss",
                str(start),
                "-i",
                str(path),
                "-t",
                str(end - start),
                "-map",
                "0:a:0",
                "-ac",
                "1",
                "-ar",
                "16000",
                str(wav),
            ],
            creationflags=0x08000000,
            capture_output=True,
        )
        if proc.returncode:
            raise ValueError("Unable to read the audio track.")
        import wave, numpy as np

        with wave.open(str(wav)) as f:
            pcm = (
                np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(
                    np.float32
                )
                / 32768.0
            )
        segments, _ = _load(folder, device).transcribe(
            pcm,
            language=lang or None,
            beam_size=1,
            word_timestamps=True,
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 520},
        )
        words = []
        for seg in segments:
            for w in seg.words or []:
                if w.word.strip() and w.end > w.start:
                    words.append(
                        [
                            round(start + w.start, 3),
                            round(min(end, start + w.end), 3),
                            w.word.strip(),
                        ]
                    )
        if low_memory:
            _load.cache_clear()
        return words


def envelope(path, start, end):
    # FFmpeg decimates the audio before reading 250 ms frames. Constant memory for decoded samples.
    cmd = [
        str(ffmpeg),
        "-v",
        "error",
        "-nostdin",
        "-ss",
        str(start),
        "-i",
        str(path),
        "-t",
        str(end - start),
        "-vn",
        "-map",
        "0:a:0",
        "-ac",
        "1",
        "-ar",
        "4000",
        "-f",
        "s16le",
        "pipe:1",
    ]
    levels = []
    with subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=0x08000000
    ) as proc:
        while block := proc.stdout.read(2000):
            samples = array("h", block)
            levels.append(
                max(
                    -78,
                    10
                    * math.log10(
                        1 + sum(map(int.__mul__, samples, samples)) / len(samples)
                    )
                    - 90.31,
                )
            )
    return levels


def analyze(path, start, end, options, lines):
    length = max(4, min(180, float(options["seconds"]), end - start))
    count = max(
        1,
        min(
            100000 if options["mode"] in ("parts", "count") else 250,
            int(options["limit"]),
        ),
    )
    if options["mode"] == "count":
        length = (end - start) / count
    if options["mode"] in ("parts", "count"):
        return [
            [
                round(start + i * length, 3),
                round(min(end, start + (i + 1) * length), 3),
                "Часть " + str(i + 1),
            ]
            for i in range(math.ceil((end - start) / length))
            if end - start - i * length > 0.09
        ][:count]
    text = options.get("keywords", "").casefold().replace("ё", "е")
    phrases = [s.strip() for s in text.split(",") if s.strip()]
    candidates = []
    import intelligence

    strict = phrases and not options.get("prioritize")
    levels = [] if strict else envelope(path, start, end)
    options["_audio"] = levels
    options["_centers"] = {}
    if (
        levels
        and max(levels) > -58
        and (options.get("rise", 2) or options.get("volume", 1))
    ):
        median = statistics.median(levels)
        for i in range(len(levels)):
            peak = levels[i]
            if (options.get("smart") and peak < -58) or peak < max(levels[max(0, i - 5) : i + 6]):
                continue
            smart = options.get("smart")
            if not smart and peak < median - 4:
                continue
            base = levels[max(0, i - 24) : max(0, i - 2)]
            baseline = statistics.median(base) if smart and base else (sum(base) / len(base) if base else median)
            gain = peak - baseline
            if smart and i and i+1 < len(levels):
                # Attenuate isolated 250 ms impulses while keeping corroborated events.
                if max(levels[i-1], levels[i+1]) < peak - 16:
                    gain = min(gain, 3)
                    power_cap = 2
                else:
                    power_cap = 25
            else:
                power_cap = 25
            power = max(0, peak - median)
            score = min(gain, 30) * options.get("rise", 2) + min(
                power_cap, power
            ) * options.get("volume", 1)
            if score > 1 and gain + power > 3:
                label = (
                    ("Всплеск +%d дБ" % round(gain))
                    if gain >= 3
                    else ("Громче фона на %d дБ" % round(power))
                )
                candidates.append((score, start + (i + 0.5) / 4, label))
    if not strict:
        import perception

        if options.get("gameVision",bool(options.get("game"))):
            import gameplay
            candidates.extend(gameplay.detect(path,start,end,levels,options.get("game") or 1))
        candidates.extend(
            perception.detect_events(path, start, end, options, candidates)
        )
    lines = sorted([row for row in lines if row[1] > start and row[0] < end])
    if phrases:
        for i, at, phrase in intelligence.occurrences(lines, text):
            candidates.append((5000, at, "Фраза «" + phrase[:40] + "»"))
    if not strict:
        for s, e, t, *_ in lines:
            if (
                "!" in t or "?" in t or intelligence.REACTION.search(t)
            ) and options.get("speech"):
                candidates.append((options["speech"] * 15, s, t[:42]))
    if not strict and options.get("chat") and options.get("chatWeight", 1) > 0:
        from collections import Counter

        buckets = Counter(
            int((t + options.get("delay", 0)) // 5)
            for t in options["chat"]
            if start <= t <= end
        )
        for block, n in buckets.items():
            if n > 1:
                candidates.append(
                    (
                        options.get("chatWeight", 1) * n * 12,
                        block * 5 + 2.5,
                        "chat · " + str(n),
                    )
                )
    if not candidates and not levels and not lines:
        raise ValueError("No audio. Split by duration or import SRT.")
    results = []

    def align(t, is_end):
        points = [
            (abs(t - row[is_end]), row[is_end])
            for row in lines
            if abs(t - row[is_end]) < min(1.7, length * 0.16)
        ]
        if points:
            return min(points)[1]
        idx = round((t - start) * 4)
        if not levels or not 0 < idx < len(levels) - 1:
            return t
        offset = min(6, round(length * 0.4))
        j = min(
            range(max(0, idx - offset), min(len(levels), idx + offset + 1)),
            key=lambda k: levels[k] + 2.5 * abs(k - idx),
        )
        return start + j / 4 if levels[j] < levels[idx] - 4 else t

    # Combine independent signals within a short event window. Do not count
    # multiple peaks of the same kind as separate corroboration.
    from collections import defaultdict

    def kind(label):
        prefix = label.split(" ")[0]
        if prefix in ("Всплеск", "Громче"):
            return "volume"
        if prefix in ("laugh", "shout", "game", "hit", "shot", "chat", "Фраза"):
            return prefix
        return "speech"

    buckets = defaultdict(dict)
    for score, t, label in candidates:
        key = kind(label)
        for j in range(int(t) - 2, int(t) + 3):
            buckets[j][key] = max(buckets[j].get(key, 0), score)

    def quality(row):
        score, t, label = row
        nearby = buckets[int(t)]
        others = sorted((min(80, v) for k,v in nearby.items() if k != kind(label)), reverse=True)[:3]
        return score + sum(others) * 0.55 + len(others) * 12

    options["_signals"] = {}
    options["_motionLift"] = {}
    for strength, center, label in sorted(candidates, key=quality, reverse=True):
        s = max(start, min(center - length * options.get("before", 0.58), end - length))
        e = min(s + length, end)
        s = max(start, align(s, 0))
        e = min(end, align(e, 1))
        if center < s and center >= start:
            s = max(start, center - 0.1)
        if not s <= center < e or any(min(e, r[1]) - max(s, r[0]) > 0 for r in results):
            continue
        if any(min(e, b) > max(s, a) for a, b in options.get("exclude", [])):
            continue
        if any(abs(s - r[0]) < options.get("gap", 0) for r in results):
            continue
        if label.startswith("game · motion"):
            options["_motionLift"][round(s,3)] = max(0,(strength/float(options.get("game") or 1)-68-35*("audio" in label))/2.7)
        options["_centers"][round(s, 3)] = center
        options["_signals"][round(s, 3)] = sorted(buckets[int(center)])
        results.append([round(s, 3), round(e, 3), label])
        if len(results) >= count:
            break
    return results
