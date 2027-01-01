"""Output filters and local framing tools shared by preview and export."""

import re, struct, subprocess
import numpy as np
import perception, production


import math

def font_name(path):
    try:
        return _font_name(path)
    except (struct.error, UnicodeError) as error:
        raise ValueError("Unsupported font data") from error


def _font_name(path):
    with path.open("rb") as f:
        f.seek(4)
        count = struct.unpack(">H", f.read(2))[0]
        f.seek(12)
        for _ in range(min(count, 256)):
            tag, _, offset, size = struct.unpack(">4sIII", f.read(16))
            if tag != b"name":
                continue
            f.seek(offset)
            data = f.read(min(size, 1024 * 1024))
            _, n, pos = struct.unpack_from(">3H", data)
            for i in range(n):
                platform, _, _, name, length, at = struct.unpack_from(
                    ">6H", data, 6 + 12 * i
                )
                if name == 1 and platform in (0, 3):
                    value = data[pos + at : pos + at + length].decode("utf-16be")
                    if re.fullmatch(r"[\w .-]{1,90}", value):
                        return value
    raise ValueError("Unsupported font name")


def follow(path, start, end, ratio, cam=False, wide=None, track=None):
    _, model = perception.paths()
    if not model:
        raise ValueError("Install YuNet")
    session = perception.yunet(model)
    meta = production.inspect(path)
    w, h = meta["width"], meta["height"]
    scale = 640 / max(w, h)
    w *= scale
    h *= scale
    length = end - start
    interval = max(0.45, length / 80)
    args = perception.media(
        path,
        start,
        length,
        "-vf",
        f"fps=1/{interval}:round=up,scale=640:640:force_original_aspect_ratio=decrease,pad=640:640:(ow-iw)/2:(oh-ih)/2,format=bgr24",
        "-an",
        "-f",
        "rawvideo",
    )
    samples = np.frombuffer(
        subprocess.check_output(args, creationflags=0x08000000), "u1"
    ).reshape(-1, 640, 640, 3)
    boxes = []
    last = None
    for j, im in enumerate(samples):
        faces = perception.locate(im, session, True)
        if wide is not None:
            xs = [x for strength, x, y in faces if strength >= 12]
            if not xs or max(xs) - min(xs) > min(w, h * ratio) * 0.78:
                a = round(j * interval, 3)
                b = round(min(length, a + interval), 3)
                if wide and abs(wide[-1][1] - a) < 0.01:
                    wide[-1][1] = b
                else:
                    wide.append([a, b])
        proposals = []
        for strength, x, y in faces:
            x, y = int(x), int(y)
            r = max(5, int(strength * 0.21))
            mouth = np.s_[max(0, y) : min(640, y + r), max(0, x - r) : min(640, x + r)]
            delta = (
                0
                if last is None or im[mouth].size == 0
                else float(np.mean(np.abs(im[mouth].astype("f") - last[mouth])))
            )
            weight = strength * (1 + min(delta / 25, 1.8))
            if cam:
                edge = max(abs(x - 320) / w, abs(y - 320) / h)
                weight = (
                    strength * (1 + 5 * edge) if strength < 0.5 * h else strength * 0.3
                )
            proposals.append((weight, strength, x, y))
        last = im
        if not proposals:
            continue
        _, sz, x, y = max(proposals)
        x -= (640 - w) / 2
        y -= (640 - h) / 2
        boxes.append([j * interval, x, y, sz])
    if not boxes:
        return []
    if cam:
        cluster = max(
            boxes,
            key=lambda p: sum(
                abs(p[1] - q[1]) + abs(p[2] - q[2]) < max(20, p[3]) for q in boxes
            ),
        )
        _, x, y, sz = np.median(
            [
                q
                for q in boxes
                if abs(cluster[1] - q[1]) + abs(cluster[2] - q[2]) < max(20, cluster[3])
            ],
            axis=0,
        )
        ww = min(w, sz * 2.6)
        hh = min(h, sz * 2.15)
        if track is not None:
            nearby = [p for p in boxes if sz*.45 <= p[3] <= sz*2.1]
            for t,xx,yy,_ in stabilize(nearby):
                track.append([t,float(np.clip((xx-.5*ww)/w,0,1-ww/w)),
                              float(np.clip((yy-.4*hh)/h,0,1-hh/h))])
        return [
            round(100 * t)
            for t in (
                np.clip((x - 0.5 * ww) / w, 0, 1 - ww / w),
                np.clip((y - 0.4 * hh) / h, 0, 1 - hh / h),
                ww / w,
                hh / h,
            )
        ]

    def shift(v, size, area):
        return (
            0.5
            if area >= size
            else float(np.clip((v - area / 2) / (size - area), 0, 1))
        )

    boxes = stabilize(boxes)
    path = []
    for t, x, y, _ in boxes:
        cx, cy = shift(x, w, h * ratio), shift(y, h, w / ratio)
        if path and abs(cx - path[-1][1]) < 0.36:
            cx = 0.6 * path[-1][1] + 0.4 * cx
            cy = 0.6 * path[-1][2] + 0.4 * cy
        path.append([round(t, 3), round(cx, 4), round(cy, 4)])
    return path


def stabilize(boxes):
    """Suppress a single face switch only when both neighbours agree."""
    result = boxes.copy()
    for i in range(1,len(boxes)-1):
        a,b,c = boxes[i-1:i+2]
        if c[0]-a[0] > 3 or abs(c[1]-a[1])+abs(c[2]-a[2]) > max(18,a[3]*.6):
            continue
        if abs(b[1]-a[1])+abs(b[2]-a[2]) > max(45,a[3]):
            result[i] = [b[0],(a[1]+c[1])/2,(a[2]+c[2])/2,b[3]]
    return result


def crop_expr(points, axis, fallback):
    if not points:
        return str(fallback)

    def val(i):
        return min(1, max(0, float(points[i][axis])))

    terms = [str(val(0))]
    for j in range(1, min(100, len(points))):
        t = float(points[j - 1][0])
        dt = max(0.01, float(points[j][0]) - t)
        if abs(val(j) - val(j - 1)) > 0.35:
            t += dt - 0.02
            dt = 0.02
        terms.append(f"({val(j) - val(j - 1):.5f})*clip((t-{t})/{dt:.4f},0,1)")
    return "'(" + "+".join(terms) + ")'"


def detect_borders(path, start):
    cp = subprocess.run(
        [
            str(production.FF),
            "-nostdin",
            "-hide_banner",
            "-ss",
            str(start),
            "-i",
            str(path),
            "-an",
            "-t",
            "10",
            "-vf",
            "fps=3,cropdetect=limit=25:round=2",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        creationflags=0x08000000,
    )
    matches = re.findall(rb"crop=(\d+):(\d+):(\d+):(\d+)", cp.stderr)
    return list(map(int, matches[-1])) if matches else []


def limit(v, a, b):
    return max(a, min(b, float(v)))


def graph_filters(graph, args, o, sources, w, h, top, duration):
    if o.get("hue"):
        graph += f",hue=h={limit(o['hue'], -180, 180)}"
    if o.get("angle"):
        graph += f",rotate={limit(o['angle'], -8, 8)}*PI/180"
    if o.get("grain"):
        graph += f",noise=alls={int(limit(o['grain'], 0, 50))}:allf=t+u"
    if o.get("shade"):
        graph += ",vignette=PI/5"
    if o.get("sharp"):
        graph += ",unsharp=5:5:1:5:5:0"
    if o.get("border"):
        graph += (
            f",drawbox=x=0:y=0:w=iw:h=ih:c=white:t={int(limit(o['border'], 1, 40))}"
        )
    if o.get("dust"):
        for j in range(16):
            graph += f",drawtext=text='•':fontcolor=white@0.52:fontsize={10 + j % 10}:x={w * ((j * 0.618) % 1)}:y='mod({j * 91}+t*{45 + j * 4},h)'"
    if o.get("bar"):
        barY = "0" if o.get("barTop") else "H-8"
        graph += f"[vbar];color=c=0xdafa55:s={w}x8:r=30:d={duration}[bar];[vbar][bar]overlay=x='-W+W*t/{duration}':y={barY}"
    audio = "0:a:0?"
    mixes = []

    def media(ident):
        index = args.count("-i")
        args.extend(["-stream_loop", "-1", "-i", sources[ident]])
        return index

    if o.get("logo") in sources:
        idx = media(o["logo"])
        size = int(w * limit(o.get("logoSize", 13), 3, 90) / 200) * 2
        x = limit(o.get("logoX", 50), 0, 100) / 100
        y = limit(o.get("logoY", 75), 0, 100) / 100
        xy = f"(W-w)*{x}:(H-h)*{y}"
        if o.get("bounce") and o.get("bg"):
            offset = 0 if o.get("flip") else top
            xy = f"'(W-w)*abs(2*mod(t,1)-1)':'{offset}+max(0,{h - top}-h)*4*pow(mod(t*2,1)-0.5,2)'"
        graph += f"[beforelogo];[{idx}:v]scale={size}:-2[logo];[beforelogo][logo]overlay={xy}"
    if o.get("promo") in sources:
        idx = media(o["promo"])
        start = limit(o.get("adTime", 1), 0, duration)
        length = limit(o.get("adLength", 3), 0.1, 120)
        graph += f"[orig];[{idx}:v]scale={w // 2}:-2,trim=duration={length},setpts=PTS-STARTPTS+{start}/TB[ad];[orig][ad]overlay=(W-w)/2:(H-h)/2:enable='between(t,{start},{start + length})':eof_action=pass"
        if o.get("adSound") and production.inspect(sources[o["promo"]])["tracks"]:
            graph += f"[vad];[{idx}:a]atrim=duration={length},asetpts=PTS-STARTPTS,adelay={int(start * 1000)}:all=1[adtrack];[vad]null"
            mixes.append("[adtrack]")
    if o.get("hits") and o.get("bg"):
        amplitude = limit(o.get("hitVolume", 40), 0, 100) * 0.003
        phase = f"mod(t+{float(o.get('loopOffset11',0))},0.5)"
        graph += f"[vloop];aevalsrc='if(lt({phase},0.042),{amplitude}*exp(-95*{phase})*sin(2*PI*440*{phase}),0)':s=44100:d={duration}[clicks];[vloop]null"
        mixes.append("[clicks]")
    if mixes:
        if production.inspect(sources[o["id"]])["tracks"]:
            mixes.insert(0, "[0:a:0]")
        graph += (
            "[va];"
            + "".join(mixes)
            + f"amix=inputs={len(mixes)}:duration=longest:normalize=0,alimiter=limit=0.95[aout];[va]null"
        )
        audio = "[aout]"
    return graph, audio


def karaoke(text, start, end, mode, color, timing=None):
    tokens = text.split()
    if not tokens:
        return []
    if not re.fullmatch(r"#[a-fA-F0-9]{6}", color):
        color = "#dafa55"
    color = color[5:7] + color[3:5] + color[1:3]
    times = [start + (end - start) * k / len(tokens) for k in range(len(tokens) + 1)]
    if (
        timing
        and len(timing) == len(tokens)
        and all(start <= a < b <= end for a, b in timing)
    ):
        times = [r[0] for r in timing] + [end]
        if mode == "word":
            return [(a, b, word) for (a, b), word in zip(timing, tokens)]
    if mode == "word":
        return [(times[k], times[k + 1], word) for k, word in enumerate(tokens)]
    if mode == "karaoke":
        return [
            (
                times[k],
                times[k + 1],
                " ".join(
                    ("{\\fscx112\\fscy112\\1c&H" + color + "&}" + v + "{\\r}")
                    if k == j
                    else v
                    for j, v in enumerate(tokens)
                ),
            )
            for k in range(len(tokens))
        ]
    return [(start, end, text)]


def speech_edits(o):
    """Cut only internal gaps or confidently timed hesitations. Keep source time for ASS."""
    start, end = o["start"], o["end"]
    lines = o.get("transcript8") or o.get("subs", [])
    manual = []
    for a,b in o.get("manualCuts",[]):
        if not (math.isfinite(a) and math.isfinite(b) and a<b):
            raise ValueError("Invalid trim range")
        if min(b,end)>max(a,start):
            manual.append((max(a,start),min(b,end)))
    if not lines and (o.get("cleanGaps") or o.get("cleanFillers")):
        raise ValueError("Speech cleanup requires a transcript / Нужна расшифровка")
    words, fillers = [], set()
    for a,b,text,*rest in sorted(lines, key=lambda x:x[0]):
        if b <= start or a >= end:
            continue
        tokens = text.split()
        ticks = rest[0] if rest else None
        if not ticks or len(ticks)!=len(tokens) or not all(a<=x<y<=b for x,y in ticks):
            ticks, tokens = [(a,b)], [text]
        for (x,y),token in zip(ticks,tokens):
            if y <= start or x >= end:
                continue
            words.append((x,y))
            if o.get("cleanFillers") and re.fullmatch(r"(?:э{2,}|э+м+|м{3,}|u+h+|u+m+)[,.…?!]*",token,re.I):
                fillers.add((x,y))
    words.sort()
    if not words and not manual:
        return o, []
    cuts = []
    removed = set()
    prev = start
    for i,(x,y) in enumerate(words):
        if i and o.get("cleanGaps") and x-prev>=1.2:
            cuts.append((prev+.18,x-.18))
        if (x,y) in fillers and x>=prev and y<=end and y-x>=.12 and (i+1==len(words) or y<=words[i+1][0]):
            cuts.append((x,y))
            removed.add((x,y))
        prev = max(prev,y)
    if len(removed)==len(words):
        cuts, removed = [], set()
    merged = []
    for a,b in sorted(cuts+manual):
        if merged and a <= merged[-1][1]+.04:
            merged[-1][1] = max(b,merged[-1][1])
        else:
            merged.append([a,b])
    cuts = merged
    if not cuts:
        return o,[]
    if len(cuts)>60:
        raise ValueError("Split into shorter clips for speech cleanup / Разделите на короткие клипы")
    kept = []
    pos = start
    for a,b in cuts:
        if a-pos>.04:
            kept.append((pos-start,a-start))
        pos = max(b,pos)
    if end-pos>.04:
        kept.append((pos-start,end-start))
    if not kept or sum(y-x for x,y in kept)<.08:
        raise ValueError("Leave at least 0.08 seconds / Оставьте хотя бы 0,08 с")
    def keep(x,y):
        return (x,y) not in removed and not any(a <= (x+y)/2 < b for a,b in manual)

    subs = []
    for a,b,text,*rest in o.get("subs",[]):
        ticks = rest[0] if rest else None
        tokens = text.split()
        if manual and (not ticks or len(ticks)!=len(tokens)) and any(a<y and b>x for x,y in manual):
            ticks = [[a+(b-a)*i/len(tokens),a+(b-a)*(i+1)/len(tokens)] for i in range(len(tokens))]
        if ticks and len(ticks)==len(tokens):
            pairs = [(token,tick) for token,tick in zip(tokens,ticks) if keep(*tick)]
            if pairs:
                subs.append([a,b," ".join(t for t,_ in pairs),[tick for _,tick in pairs]])
        elif (a,b) not in removed:
            subs.append([a,b,text])
    return dict(o,subs=subs), kept


def splice(graph, audio, ranges, sound):
    """Trim rendered frames and audio at identical source timestamps before encoding."""
    count = len(ranges)
    graph += f";[out]split={count}" + "".join(f"[v8{i}]" for i in range(count))
    if sound:
        src = "[0:a:0]" if audio=="0:a:0?" else audio
        graph += f";{src}aresample=48000,apad=whole_dur={ranges[-1][1]},asplit={count}" + "".join(f"[a8{i}]" for i in range(count))
    pairs = ""
    for i,(a,b) in enumerate(ranges):
        graph += f";[v8{i}]trim=start={a}:end={b},setpts=PTS-STARTPTS[vc{i}]"
        pairs += f"[vc{i}]"
        if sound:
            graph += f";[a8{i}]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[ac{i}]"
            pairs += f"[ac{i}]"
    graph = graph.replace("[out]", "[precut8]")
    graph += f";{pairs}concat=n={count}:v=1:a={int(sound)}[out]"
    return (graph+"[speech8]", "[speech8]") if sound else (graph,audio)
