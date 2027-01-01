"""Local ranking, language-aware boundaries and cross-segment selection."""

import bisect, math, re, statistics
from functools import lru_cache

CATEGORIES = {
    "dialogue": (
        "two people having an intimate conversation",
        "разговор, беседа, личный диалог, вопрос и ответ",
    ),
    "humor": (
        "a funny comedy scene with people laughing",
        "шутка, смешная история, смех и юмор",
    ),
    "conflict": (
        "people arguing angrily, a confrontation",
        "злой спор, конфликт, ссора и обвинения",
    ),
    "intrigue": (
        "a suspenseful mysterious discovery",
        "тайна, неожиданное открытие, загадка и интрига",
    ),
    "emotion": (
        "an emotional person crying or embracing",
        "признание в любви, грусть и сильные эмоции",
    ),
    "action": (
        "an action movie fight, explosion or chase",
        "погоня, выстрелы, драка и взрыв",
    ),
}
REACTION = re.compile(
    r"\b(?:ого|жесть|смотри(?:те)?|вау|невероятно|обалдеть|ничего себе|прикинь|нифига|капец|пипец|офигеть|wow|omg|unbelievable|no way|what the|holy)\b",
    re.I,
)


@lru_cache(maxsize=16384)
def stem(word):
    if len(word) < 5:
        return word
    s = re.sub(
        r"(иями|ями|ами|ого|ему|ому|ыми|его|ого|ать|ить|ах|ях|ов|ей|ом|ам|ую|ая|ый|ые|ий|ой|ам|ям|а|я|и|ы|у|е|о|ю|ing|ed|es|s)$",
        "",
        word,
    )
    return s if len(s) >= 3 else word


def tokens(s):
    return [stem(x) for x in re.findall(r"\w+", s.casefold().replace("ё", "е"))]


def occurrences(lines, phrase):
    needles = [(s.strip(), tokens(s)) for s in phrase.split(",") if s.strip()]
    words = []
    for i, (a, b, t, *extra) in enumerate(lines):
        for j, word in enumerate(tokens(t)):
            at = extra[0][j][0] if extra and extra[0] and len(extra[0]) > j else a
            words.append((word, i, at))
    for k, (word, i, t) in enumerate(words):
        for text, needle in needles:
            if not needle or needle[0] != word:
                continue
            chunk = words[k : k + len(needle)]
            if [r[0] for r in chunk] == needle and chunk[-1][2] - t <= max(
                10, len(needle)
            ):
                yield i, t, text
                break


class Context:
    def __init__(self, start, end, lines, levels=()):
        self.start, self.end = start, end
        self.lines = sorted(
            [row for row in lines if row[1] > start and row[0] < end],
            key=lambda r: r[0],
        )
        self.times = [r[0] for r in self.lines]
        self.levels = levels
        self.base = statistics.median(levels) if levels else -70
        self.pauses = []
        self.edges = []
        right = start
        for a,b,*_ in self.lines:
            if a >= right:
                self.edges.append(a)
            elif self.edges and self.edges[-1] == right:
                self.edges.pop()
            right = max(right, b)
            self.edges.append(right)
        self.edges.sort()
        for i, (a, b, t, *_) in enumerate(self.lines):
            gap = self.lines[i + 1][0] - b if i + 1 < len(self.lines) else 0
            if gap > 0.24 or re.search("[?!….]$", t.strip()):
                self.pauses.append(
                    (b + min(0.12, max(0, gap / 2)), 2 if gap > 0.45 else 1)
                )
        self.pauses.sort()

    def near(self, t, lo, hi):
        points = self.pauses[
            bisect.bisect_left(self.pauses, (lo,)) : bisect.bisect_right(
                self.pauses, (hi, 3)
            )
        ]
        if points:
            return max(points, key=lambda x: x[1] - 0.65 * abs(t - x[0]))[0]
        i = bisect.bisect_right(self.times, t)
        if i and self.lines[i-1][1] > t:
            edges = self.edges[bisect.bisect_left(self.edges,lo):bisect.bisect_right(self.edges,hi)]
            if edges:
                return min(edges, key=lambda x: abs(t-x))
        if self.levels:
            idx = range(
                max(0, math.ceil((lo - self.start) * 4)),
                min(len(self.levels), int((hi - self.start) * 4) + 1),
            )
            j = min(
                idx,
                key=lambda i: self.levels[i] + abs(self.start + i / 4 - t) * 3,
                default=None,
            )
            if j is not None and self.levels[j] < self.base - 4:
                return self.start + j / 4
        return min(hi, max(lo, t))

    def bounds(self, s, e, center, o):
        minimum = min(self.end - self.start, max(1, float(o.get("minimum", 4))))
        maximum = min(
            self.end - self.start, max(minimum, float(o.get("maximum", o["seconds"])))
        )
        d = min(maximum, max(minimum, e - s))
        radius = min(10, max(1, d * 0.32))
        center = min(max(center, self.start), self.end - 0.001)
        s = max(self.start, min(self.end - d, max(s, center - d + 0.01)))
        lo = max(self.start, s - radius, center - maximum + 0.05)
        hi = min(center, self.end - minimum, s + radius)
        s = (
            self.near(s, lo, hi)
            if lo <= hi
            else max(self.start, min(center, self.end - d, center - d * 0.55))
        )
        lo = max(center + 0.05, s + minimum)
        hi = min(s + maximum, self.end)
        e = (
            self.near(
                s + d,
                max(lo, min(hi, s + d - radius)),
                min(hi, max(lo, s + d + radius)),
            )
            if lo <= hi
            else hi
        )
        # A long phrase can end just beyond the length cap. Shift both edges together.
        j = bisect.bisect_left(self.times, e)
        if j and self.lines[j-1][1] > e+.08:
            finish = self.lines[j-1][1]
            lower = max(self.start,finish-maximum)
            upper = min(center, finish-minimum, s+radius)
            if finish <= self.end and finish-e <= radius and lower <= upper:
                shifted = self.near(s, lower, upper)
                k = bisect.bisect_left(self.times, shifted)
                if not k or self.lines[k-1][1] <= shifted+.05:
                    s,e = shifted,finish
        return round(max(self.start, s), 3), round(min(self.end, e), 3)

    def fingerprint(self, s, e):
        i = bisect.bisect_left(self.times, s)
        rows = self.lines[i:bisect.bisect_left(self.times, e)]
        words = tokens(" ".join(row[2] for row in rows))
        return set(zip(words, words[1:], words[2:])) if len(words) >= 5 else set()

    def contrast(self, s, e):
        lo = max(0, int((s-self.start)*4))
        hi = int((e-self.start)*4)
        local = self.levels[max(0,lo-80):lo] + self.levels[hi:hi+80]
        clip = self.levels[lo:hi]
        if len(clip) < 3 or not local:
            return 0
        sustained = max(min(a,b) for a,b in zip(clip,clip[1:]))
        if max(clip) - sustained > 16:
            return -2
        return int(sustained > max(-50,statistics.median(local)+9))

    def score(self, s, e, reason):
        i = bisect.bisect_left(self.times, s)
        rows = self.lines[i : bisect.bisect_left(self.times, e)]
        head = " ".join(r[2] for r in rows if r[0] < s + 3.5)
        body = " ".join(r[2] for r in rows)
        score = 1.5
        if i and self.lines[i-1][1] > s+.12:
            score -= 1
        if rows and rows[-1][1] > e+.12:
            score -= 1
        if rows and "?" in head and len(rows)>1 and rows[-1][1] <= e+.05:
            score += .6
        words = tokens(body)
        if len(words) >= 8 and len(set(words)) < .35*len(words):
            score -= 1.5
        if rows:
            score += 0.7 + 1.3 * bool(REACTION.search(head) or re.search("[!?]", head))
            score += 0.7 * bool(re.search("[.!?…]$", body.strip())) + 0.8 * bool(
                REACTION.search(body)
            )
            if (
                i == 0
                or self.lines[i - 1][1] < s - 0.25
                or self.lines[i - 1][2].endswith((".", "!", "?"))
            ):
                score += 0.8
            if re.match(r"^(а |и |ну |and |but )", head, re.I):
                score -= 0.5
        audio = self.levels[
            max(0, int((s - self.start) * 4)) : int((e - self.start) * 4)
        ]
        if audio:
            score += min(2, max(0, (max(audio) - self.base) / 10))
            if max(audio[:12], default=-80) > self.base + 6:
                score += 0.8
        if re.search(r"^(laugh|shout|game|hit|shot|chat|Фраза|CLIP|E5)\b", reason):
            score += 2
        return max(1, min(10, round(score)))


def hourly(items, limit, maximum, previous=()):
    """Highest-ranked cuts first, with a rolling one-hour cap even out of order."""
    seen = sorted(t[0] for t in previous)
    chosen = []
    for candidate in items:
        s, e = candidate[:2]
        if any(min(e, b) > max(s, a) for a, b, *_ in [*previous, *chosen]):
            continue
        pos = bisect.bisect_left(seen, s)
        trial = seen[:pos] + [s] + seen[pos:]
        if any(
            trial[j + limit] - trial[j] < 3600
            for j in range(max(0, pos - limit), min(pos + 1, len(trial) - limit))
        ):
            continue
        seen = trial
        chosen.append(candidate)
        if len(chosen) >= maximum:
            break
    return chosen


def refine(path, start, end, o, lines, results):
    import engine

    if not results:
        return []
    parts = o["mode"] in ("parts", "count")
    levels = o.get("_audio")
    if levels is None:
        levels = engine.envelope(path, start, end)
    ctx = Context(start, end, lines, levels)
    reactions = []
    if parts and o.get("rate"):
        import perception

        reactions = perception.detect_events(path, start, end, o, [])
    rated = []
    signals = {}
    smart = o["mode"] == "peaks" and o.get("smart")
    last = start
    for j, (s, e, reason) in enumerate(results):
        evidence = o.get("_signals", {}).get(s, [])
        original_start = s
        motion_lift = o.get("_motionLift",{}).get(s)
        if parts and o.get("snap"):
            s = last
            if j + 1 < len(results):
                r = min(2, (e - s) * 0.22, (results[j + 1][1] - e) * 0.22)
                e = round(ctx.near(e, e - r, e + r), 3)
            last = e
        if not parts and o.get("adaptive"):
            center = o.get("_centers", {}).get(s, s + (e - s) * o.get("before", 0.58))
            a, b = ctx.bounds(s, e, center, o)
            if not any(min(b, y) > max(a, x) for x, y, *_ in rated) and not any(
                min(b, y) > max(a, x) for x, y in o.get("exclude", [])
            ):
                s, e = a, b
            else:
                shortest = min(end - start, o.get("minimum", 4))
                if not shortest - 0.002 <= e - s <= o.get(
                    "maximum", o["seconds"]
                ) + 0.002 or any(min(e, y) > max(s, x) for x, y, *_ in rated):
                    continue
        if any(min(e, y) > max(s, x) for x, y in o.get("exclude", [])):
            continue
        grade = ctx.score(s, e, reason)
        if o["mode"] == "movie":
            cut = re.fullmatch(r"scene · (\d+)%", reason)
            if cut:
                grade = min(10, grade + round(int(cut[1]) * .075))
        if smart:
            if motion_lift is not None:
                # A nearby volume peak and the motion detector's audio check are one signal.
                # Reserve the upper scores for independent reactions, speech or chat.
                corroboration = sorted(set(evidence)-{"game","volume"})
                center = o.get("_centers",{}).get(original_start, (s+e)/2)
                idx = max(0,round((center-start)*4))
                neighborhood = levels[max(0,idx-24):idx+25]
                burst = levels[max(0,idx-3):idx+5]
                audio_bonus = 0
                if burst and "audio" in reason:
                    # Use the second loudest sample so a single click cannot dominate.
                    sustained = sorted(burst)[-min(2,len(burst))]
                    rise = max(0,sustained-statistics.median(neighborhood))
                    audio_bonus = 0.55 + 1.65*rise/(rise+10)
                grade = 2.5 + motion_lift/15.0 + audio_bonus
                grade += min(2.5, len(corroboration)*1.25) + .4*ctx.contrast(s,e)
                grade = round(max(1,min(10,grade)),1)
                if corroboration:
                    signals[s] = " + ".join(corroboration)
            else:
                bonus = min(3, max(0,len(evidence)-1))
                grade = max(1,min(10, grade + bonus + ctx.contrast(s,e)))
                if len(evidence) > 1:
                    signals[s] = " + ".join(evidence)
        if reactions:
            best = max((r for r in reactions if s <= r[1] < e), default=None)
            if best:
                grade = min(10, grade + 2)
                reason += " · " + best[2]
        if parts and o.get("rate") and o.get("chatWeight", 1) > 0:
            chat = sum(1 for t in o.get("chat", []) if s <= t + o.get("delay", 0) < e)
            grade = min(10, grade + int(chat >= 3) + int(chat >= 12))
        if grade >= int(o.get("minScore", 1)):
            rated.append([s, e, reason, grade])
    if parts and o.get("rate") or o["mode"] == "peaks":
        rated.sort(key=lambda r: (r[2].startswith("Фраза"), r[3]), reverse=True)
    if smart:
        kept, seen = [], []
        for a,b,reason,score in rated:
            if o.get("unique", True) and not reason.startswith("Фраза"):
                key = ctx.fingerprint(a,b)
                if key and any(len(key & prev) >= .78 * len(key | prev) for prev in seen):
                    continue
                if key:
                    seen.append(key)
            if a in signals:
                reason += " · " + signals[a]
            kept.append([a,b,reason,score])
        rated = kept
    return [[a, b, f"{reason} · {score}/10"] for a, b, reason, score in rated]


def stage_progress(report, index, count):
    """Map progress within one stage to the same units across the whole job."""
    if not report or count == 1:
        return report
    return lambda done, total: report(index * total + done, count * total)


def category(path, start, end, o, lines):
    import semantic

    kinds = list(dict.fromkeys(k for k in o.get("categories", []) if k in CATEGORIES))
    if len(kinds) > 1:
        cache, groups = {}, []
        for i,k in enumerate(kinds):
            part = dict(o, category=k, categories=[], _features11=cache,
                        progress=stage_progress(o.get("progress"),i,len(kinds)))
            groups.append(category(path,start,end,part,lines))
        chosen = []
        for i in range(max(map(len,groups))):
            for k,group in zip(kinds,groups):
                if i < len(group):
                    a,b,label = group[i]
                    if not any(min(b,y)>max(a,x) for x,y,_ in chosen):
                        chosen.append([a,b,label+" · "+k])
        return chosen
    pic, text = CATEGORIES[kinds[0] if kinds else o["category"]]
    visual = o.get("visual", True) and semantic.path("clip")
    speech = lines and o.get("meaning", True) and semantic.path("e5")
    if not (visual or speech):
        raise ValueError("Enable CLIP or E5 with captions")
    hits = []
    stages = []
    if speech:
        stages.append(("e5", text))
    if visual:
        stages.append(("clip", pic))
    for index, (mode, query) in enumerate(stages):
        progress = stage_progress(o.get("progress"), index, len(stages))
        found = semantic.rank(
            path,
            start,
            end,
            {**o, "mode": mode, "keywords": query, "progress": progress},
            [l[:3] for l in lines],
        )
        for i, (s, e, label) in enumerate(found):
            hits.append([s, e, label, 1 / (1 + i)])
    for hit in hits:
        hit[3] += sum(
            0.4
            for a, b, label, _ in hits
            if min(hit[1], b) > max(hit[0], a) and label[:2] != hit[2][:2]
        )
    chosen = []
    for s, e, t, _ in sorted(hits, key=lambda r: -r[-1]):
        if not any(min(b, e) > max(a, s) for a, b, _ in chosen):
            chosen.append([s, e, t])
    return chosen
