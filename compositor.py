"""Clip-specific compositing and optional pause-and-resume inserts."""

import math, random, tempfile
from pathlib import Path
import production, encoding11, finishing
from finishing import limit

LOOPS = ["orbit", "weave", "pulse", "maze", "petals", "cascade", "spiral", "drop", "vault"]


def configure(opts, app):
    o = dict(opts)
    rand = random.Random(f"{o['id']}:{o['start']}")
    if o.get("vary"):
        for name, spread in [("angle", 3), ("hue", 14), ("zoom", 6)]:
            v = limit(o.get("vary" + name, spread), 0, 100)
            o[name] = o.get(name, 100 if name == "zoom" else 0) + rand.uniform(
                0 if name == "zoom" else -v, v
            )
    if o.get("bg") and o.get("randomLoop"):
        o["bg"] = app.motions[rand.choice(LOOPS)]
    if o.get("bg") in app.motions.values():
        o["motion"] = True
    if o.get("autoLabels") and (o.get("camera") or o.get("autoCam")):
        upper = float(o.get("camY", 0)) < 50
        o["titleY"] = 38 if upper else 12
        o["y"] = 72 if upper else 55
    return o


def moments(o):
    duration = o["end"] - o["start"]
    values = []
    for raw in str(o.get("adTimes", "")).split(",")[:12]:
        if not raw.strip():
            continue
        seconds = 0
        for num in raw.strip().split(":"):
            seconds = seconds * 60 + float(num)
        if not math.isfinite(seconds):
            raise ValueError("Check overlay timestamps")
        values.append(seconds)
    out = []
    for t in values or [float(o.get("adTime", 1))]:
        if not 0 <= t < duration:
            continue
        ends = [
            r[1] - o["start"]
            for r in o.get("subs", [])
            if 0 < r[1] - o["start"] < duration and abs(r[1] - o["start"] - t) <= 1.6
        ]
        if o.get("adAlign") and ends:
            t = min(ends, key=lambda e: abs(e - t))
        t = round(t, 3)
        if not any(abs(t - p) < 0.1 for p in out):
            out.append(t)
    return sorted(out)


def mask(graph, box, w, h, index):
    bx, by, bw, bh = [limit(v, 0, 100) for v in box]
    bw, bh = max(16, int(w * bw / 200) * 2), max(16, int(h * bh / 200) * 2)
    bx, by = min(w - bw, int(w * bx / 200) * 2), min(h - bh, int(h * by / 200) * 2)
    return (
        graph
        + f",split=2[base{index}][patch{index}];[patch{index}]crop={bw}:{bh}:{bx}:{by},boxblur=4:3[soft{index}];[base{index}][soft{index}]overlay={bx}:{by}"
    )


def auto_masks(o, app):
    import banner, advanced

    path = app.sources[o["id"]]
    meta = production.inspect(path)
    w, h = meta["width"], meta["height"]
    boxes = []
    if o.get("moveMask11"):
        graph = "null"
        duration = o["end"]-o["start"]
        count = min(16, max(2,math.ceil(duration/1.5)))
        dt = duration/count
        for i in range(count):
            box = banner.detect(path,o["start"]+(i+.5)*dt,advanced.powershell)
            if box:
                graph = mask(graph,box,w,h,"track"+str(i))+f":enable='gte(t,{i*dt})*lt(t,{(i+1)*dt})'"
        return graph+","
    for i in range(3):
        t = o["start"] + (o["end"] - o["start"]) * (i + 0.25) / 3
        box = banner.detect(path, t, advanced.powershell)
        if box and not any(
            sum(abs(a - b) for a, b in zip(box, other)) < 10 for other in boxes
        ):
            boxes.append(box)
    graph = "null"
    for i, box in enumerate(boxes):
        graph = mask(graph, box, w, h, "auto" + str(i))
    return graph + ","


def overlay_settings(o, w):
    return (
        int(w * limit(o.get("adSize", 50), 5, 100) / 200) * 2,
        limit(o.get("adX", 50), 0, 100) / 100,
        limit(o.get("adY", 50), 0, 100) / 100,
        limit(o.get("adSpeed", 100), 50, 200) / 100,
        limit(o.get("adVolume", 100), 0, 200) / 100,
    )


def timeline(o):
    start, end = o["start"], o["end"]
    cleaned, ranges = finishing.speech_edits(o) if any(o.get(k) for k in (
        "manualCuts","cleanGaps","cleanFillers")) else (o,[])
    ranges = ranges or [(0,end-start)]
    def at(t):
        return round(sum(max(0,min(t,b)-a) for a,b in ranges), 6)
    duration = at(end-start)
    markers = []
    if o.get("promo"):
        for t in moments(o):
            s = at(t)
            if s < duration-.03 and (not markers or s-markers[-1]>=.099):
                markers.append(s)
    hold = limit(o.get("adLength",3),.15,120) if o.get("adFreeze") else 0
    subs = []
    for s,e,text,*_ in cleaned.get("subs",[]):
        a,b = at(s-start),at(e-start)
        if b>a:
            subs.append([a+hold*sum(t<=a for t in markers),b+hold*sum(t<b for t in markers),text])
    return dict(times=markers,base=duration,duration=duration+len(markers)*hold,subs=subs)


def with_breaks(o, dest, app):
    plan = timeline(o)
    times = plan["times"]
    freeze = bool(o.get("adFreeze"))
    length = limit(o.get("adLength", 3), 0.15, 120)
    duration = plan["base"]
    fps = 60 if o.get("fps60") else 30
    promo = app.sources[o["promo"]]
    with tempfile.TemporaryDirectory(dir=app.cache) as wd:
        base = Path(wd) / "base.mp4"
        app.render({**o, "promo": None}, base)
        if not times:
            import shutil

            shutil.copyfile(base, dest)
            return
        meta = production.inspect(base)
        w, h = meta["width"], meta["height"]
        width, x, y, speed, gain = overlay_settings(o, w)
        args = ["-i", base]
        graph = []
        if not meta["tracks"]:
            graph.append(f"anullsrc=cl=stereo:r=48000:d={duration}[empty]")
        audio = "[0:a]" if meta["tracks"] else "[empty]"
        graph.append(
            f"{audio}aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={duration}[maina]"
        )
        if freeze:
            endpoints = [0] + times + [duration]
            parts = [(a, b) for a, b in zip(endpoints, endpoints[1:]) if b > a]
            if times[0] == 0:
                parts.insert(0, (0, 0))
            count = len(parts)
            graph.append(
                f"[0:v]split={count}" + "".join(f"[v{i}]" for i in range(count))
            )
            graph.append(
                f"[maina]asplit={count}" + "".join(f"[a{i}]" for i in range(count))
            )
            for i, (a, b) in enumerate(parts):
                hold = 0 if i == count - 1 else length
                graph.append(
                    f"[v{i}]trim=start={a}:end={max(a + 0.04, b)},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold},trim=duration={b - a + hold}[vv{i}]"
                )
                graph.append(
                    f"[a{i}]atrim=start={a}:end={max(a + 0.01, b)},asetpts=PTS-STARTPTS,apad,atrim=duration={b - a + hold}[aa{i}]"
                )
            graph.append(
                "".join(f"[vv{i}][aa{i}]" for i in range(count))
                + f"concat=n={count}:v=1:a=1[back][aud]"
            )
        else:
            graph.extend(["[0:v]null[back]", "[maina]anull[aud]"])
        sound = bool(o.get("adSound") and production.inspect(promo)["tracks"])
        mixes = ["[aud]"]
        video = "[back]"
        text = " ".join(o.get("adLabel", "").split())[:250]
        if text:
            (Path(wd) / "label.txt").write_text(text, "utf8")
        for i, t in enumerate(times):
            at = t + i * length if freeze else t
            end = at + length
            args += ["-stream_loop", "-1", "-i", promo]
            active = f"enable='between(t,{at},{end})'"
            tone = o.get("adTone")
            if tone in ("dim", "blur"):
                fx = "boxblur=12:2" if tone == "blur" else "eq=brightness=-0.28"
                graph.append(f"{video}{fx}:{active}[tone{i}]")
                video = f"[tone{i}]"
            graph.append(
                f"[{i + 1}:v]scale={width}:-2,setpts=(PTS-STARTPTS)/{speed},trim=duration={length},setpts=PTS+{at}/TB[p{i}]"
            )
            label = (
                f",drawtext=textfile=label.txt:expansion=none:fontsize={int(w * 0.036)}:fontcolor=white:borderw=2:x=(w-text_w)/2:y=h*.88:{active}"
                if text
                else ""
            )
            graph.append(
                f"{video}[p{i}]overlay=(W-w)*{x}:(H-h)*{y}:{active}:eof_action=pass{label}[o{i}]"
            )
            video = f"[o{i}]"
            if sound:
                graph.append(
                    f"[{i + 1}:a]atempo={speed},volume={gain},atrim=duration={length},asetpts=PTS-STARTPTS,adelay={round(at * 1000)}:all=1[promo{i}]"
                )
                mixes.append(f"[promo{i}]")
        graph.append(
            "".join(mixes)
            + f"amix=inputs={len(mixes)}:duration=first:normalize=0,alimiter=limit=0.95[outa]"
        )
        encoding11.encode(app, o,
            args
            + [
                "-filter_complex",
                ";".join(graph),
                "-map",
                video,
                "-map",
                "[outa]",
                "-t",
                duration + (len(times) * length if freeze else 0),
                "-r",
                fps,
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                18,
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-movflags",
                "+faststart",
                dest,
            ],
            wd,
        )


def decorations(o, w, h):
    def event(style, txt, x, y, seconds):
        if not txt:
            return ""
        safe = (
            " ".join(str(txt).split())
            .replace("\\", "／")
            .replace("{", "(")
            .replace("}", ")")
        )
        n = round(100 * min(o["end"] - o["start"], float(seconds or 1e6)))
        return f"Dialogue: 2,0:00:00.00,{n // 360000}:{n // 6000 % 60:02}:{n // 100 % 60:02}.{n % 100:02},{style},,0,0,0,,{{\\pos({int(w * x / 100)},{int(h * y / 100)})}}{safe}\n"

    return event(
        "Lower",
        o.get("lowerText", ""),
        limit(o.get("lowerX", 50), 0, 100),
        limit(o.get("lowerY", 85), 0, 100),
        o.get("lowerTime", 0),
    ) + event(
        "Title",
        o.get("partLabel", ""),
        limit(o.get("partX", 75), 0, 100),
        limit(o.get("partY", 10), 0, 100),
        o.get("titleDuration"),
    )
