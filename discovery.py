"""Search orchestration, opening matching and scoring."""

import math, re, subprocess
import numpy as np
import engine, perception, semantic


def fingerprint(path, start, length):
    raw = subprocess.check_output(
        perception.media(
            path,
            start,
            length,
            "-an",
            "-vf",
            "fps=1,scale=16:10,format=gray",
            "-f",
            "rawvideo",
        ),
        creationflags=0x08000000,
    )
    return np.frombuffer(raw, "u1").reshape(-1, 160).astype("f")


def openings(paths):
    signatures = [fingerprint(p, 0, 240) for p in paths]
    output = []
    for i, a in enumerate(signatures):
        match = np.zeros(len(a), bool)
        for j, b in enumerate(signatures):
            if i == j or not len(a) or not len(b):
                continue
            # Mean square difference with a consistent time offset over successive frames.
            d = (
                (a * a).mean(1)[:, None]
                + (b * b).mean(1)[None, :]
                - 2 * (a @ b.T) / 160
            )
            for offset in range(1 - len(a), len(b)):
                similar = np.diag(d, offset) < 115
                start = max(0, -offset)
                for run in re.finditer("1{5,}", "".join(np.where(similar, "1", "0"))):
                    s, e = start + run.start(), start + run.end()
                    if np.std(a[s:e], axis=0).mean() > 3:
                        match[s:e] = True
        output.append(
            [
                [m.start(), m.end()]
                for m in re.finditer("1+", "".join(np.where(match, "1", "0")))
            ]
        )
    return output


def captions(path, start, end, lang):
    out = []
    while start < end:
        stop = min(start + 360, end)
        for a, b, text in engine.transcribe(path, start, stop, lang):
            if (
                out
                and a - out[-1][1] < 0.55
                and len(out[-1][2].split()) < 6
                and not out[-1][2].endswith(("!", "?", "."))
            ):
                out[-1][1] = b
                out[-1][2] += " " + text
            else:
                out.append([a, b, text])
        start = stop
    return out


def find(path, start, end, opts, lines):
    import production

    o = dict(opts)
    limit = int(o["limit"])
    mode = o["mode"]
    if mode == "parts" and o.get("entire"):
        limit = math.ceil((end - start) / o["seconds"])
    o["limit"] = max(1, limit)
    if mode in ("clip", "e5"):
        results = semantic.rank(path, start, end, o, lines)
    elif mode == "movie":
        results = production.movie_scenes(path, start, end, o)
    else:
        results = engine.analyze(path, start, end, o, lines)
    if mode in ("parts", "count") and o.get("rate"):
        levels = engine.envelope(path, start, end)

        def strength(part):
            a, b, _ = part
            samples = levels[int((a - start) * 4) : int((b - start) * 4)]
            return (
                float(np.percentile(samples, 90)) - float(np.mean(samples))
                if samples
                else 0
            ) + sum("!" in s or "?" in s for t, _, s in lines if a <= t < b)

        results.sort(key=strength, reverse=True)
    blocked = o.get("exclude", [])
    results = [
        r for r in results if not any(min(r[1], b) > max(r[0], a) for a, b in blocked)
    ]
    if o.get("gambling"):
        results = [r for r in results if not semantic.gambling(path, r[0], r[1], lines)]
    return results


def title(lines, start, end):
    phrases = [s.strip() for a, b, s in lines if a < end and b > start and s.strip()]
    return max(
        phrases,
        key=lambda t: 15 * int("!" in t or "?" in t) + min(len(t), 45),
        default="",
    )[:80]
