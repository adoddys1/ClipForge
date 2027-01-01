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


def openings(paths,offsets=None):
    offsets = offsets or [0]*len(paths)
    signatures = [fingerprint(p, t, 240) for p,t in zip(paths,offsets)]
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
                [offsets[i]+m.start(), offsets[i]+m.end()]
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
                out[-1][3].append([a, b])
            else:
                out.append([a, b, text, [[a, b]]])
        start = stop
    return out


def find(path, start, end, opts, lines):
    import production

    import intelligence

    o = dict(opts)
    timed = lines
    lines = [x[:3] for x in lines]
    limit = int(o["limit"])
    mode = o["mode"]
    if mode == "parts" and o.get("entire"):
        limit = math.ceil((end - start) / o["seconds"])
    o["limit"] = max(1, limit)
    if mode == "peaks" and o.get("smart"):
        o["limit"] = min(250, max(15, limit * 4))
    if mode == "category":
        results = intelligence.category(path, start, end, o, lines)
    elif mode in ("clip", "e5"):
        results = semantic.rank(path, start, end, o, lines)
    elif mode == "movie":
        results = production.movie_scenes(path, start, end, o)
    else:
        results = engine.analyze(path, start, end, o, timed)
    if o.get("smart") or o.get("rate") or o.get("snap"):
        results = intelligence.refine(path, start, end, o, lines, results)
    blocked = o.get("exclude", [])
    results = [
        r for r in results if not any(min(r[1], b) > max(r[0], a) for a, b in blocked)
    ]
    if o.get("gambling"):
        results = [r for r in results if not semantic.gambling(path, r[0], r[1], lines)]
    return results[:limit]


def title(lines, start, end):
    phrases = [s.strip() for a, b, s, *_ in lines if a < end and b > start and s.strip()]
    return max(
        phrases,
        key=lambda t: 15 * int("!" in t or "?" in t) + min(len(t), 45),
        default="",
    )[:80]
