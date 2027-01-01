import storage,release,archives,encoding11
import math, os, re, secrets, subprocess, sys, tempfile, urllib.request, urllib.error, urllib.parse
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "4"
import finishing, library6, compositor
import discovery, semantic, advanced, sharing, production, json, shutil
import webview, bottle, engine, perception, settings, providers, threading

ROOT = Path(__file__).resolve().parent
FF = ROOT / "ffmpeg.exe"
app = bottle.Bottle()
sources = {}
batches = {}
tmp = tempfile.TemporaryDirectory(prefix="ClipForge-", ignore_cleanup_errors=True)
cache = Path(tmp.name)


def add(path):
    ident = secrets.token_hex(18)
    sources[ident] = Path(path)
    return ident


rings = add(ROOT / "rings.mp4")
motions = {name: add(ROOT / "motion" / (name + ".mp4")) for name in compositor.LOOPS}
advanced.app = sys.modules[__name__]


@app.get("/")
def home():
    bottle.response.set_header("Cache-Control", "no-store")
    lang = "en" if settings.read().get("locale") == "en" else "ru"
    return (
        (ROOT / "editor.html")
        .read_text("utf-8-sig")
        .replace("__STYLE__", (ROOT / "editor.css").read_text("utf8"))
        .replace(
            "__SCRIPT__",
            "\n".join(
                (ROOT / f).read_text("utf8")
                for f in ["editor.js", "automation.js", "extensions.js", "studio6.js", "studio11.js"]
            ),
        )
        .replace("__LOCALE__", lang).replace("__VERSION__",release.VERSION).replace("__CHANNEL__","Beta" if release.BETA else "").replace("__BETA__",str(release.BETA).lower())
        .replace("__RINGS__", rings)
    )


@app.get("/media/<id>")
def media(id):
    if id not in sources:
        bottle.abort(404)
    p = sources[id]
    return bottle.static_file(
        p.name,
        root=str(p.parent),
        headers={
            "Cache-Control": "no-store",
            "Cross-Origin-Resource-Policy": "same-origin",
        },
    )


def ff(args, folder=cache):
    cp = subprocess.run(
        [
            str(FF),
            "-hide_banner",
            "-loglevel",
            "error",
            "-nostdin",
            "-y",
            *map(str, args),
        ],
        cwd=folder,
        creationflags=0x08000000,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if cp.returncode:
        raise ValueError("FFmpeg: " + cp.stderr.decode("utf8", "replace")[:480])
    return cp.stdout


def timestamp(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def ass(o, w, h, top):
    font = (
        o["font"]
        if o["font"] in ["Arial", "Segoe UI", "Verdana", "Impact"]
        else "Arial"
    )
    if o.get("fontId") in sources:
        font = finishing.font_name(sources[o["fontId"]])
    color = o["color"]
    if not re.fullmatch("#[a-fA-F0-9]{6}", color):
        raise ValueError("Invalid color")
    color = "&H00" + color[5:7] + color[3:5] + color[1:3]
    scale = min(w, h)
    fs = round(scale * o["size"] / 100)
    outline = round(scale * o["stroke"] / 500, 1)
    edge = o.get("textEdge", "#101010")
    edge = (
        (edge[5:7] + edge[3:5] + edge[1:3])
        if re.fullmatch("#[a-fA-F0-9]{6}", edge)
        else "101010"
    )
    txt = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
ScaledBorderAndShadow: yes
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{font},{fs * 1.12},{color},&HFFFFFF,&H00{edge},&H78000000,-1,0,0,0,100,100,0,0,1,{outline},1,5,40,40,0,1
Style: Lower,Arial,{scale * finishing.limit(o.get("lowerSize", 6), 2, 18) / 100},&H00FFFFFF,&HFFFFFF,&H00{edge},&H78000000,-1,0,0,0,100,100,0,0,1,{scale * 0.006},1,5,40,40,0,1
Style: Title,Arial,{scale * finishing.limit(o.get("titleSize", 9), 2, 18) / 100},&H00FFFFFF,&HFFFFFF,&H00{edge},&H78000000,-1,0,0,0,100,100,0,0,1,{scale * 0.008},1,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    txt += compositor.decorations(o, w, h)

    def event(start, end, style, y, text, trusted=False):
        x = (
            round(w * finishing.limit(o.get("titleX", 50), 0, 100) / 100)
            if style == "Title"
            else w // 2
        )
        s = (
            " ".join(text.split())
            .replace("\\", "／")
            .replace("{", "(")
            .replace("}", ")")
        )
        if trusted:
            s = text
        return f"Dialogue: 0,{timestamp(start)},{timestamp(end)},{style},,0,0,0,,{{\\pos({x},{round(y)})}}{s}\n"

    if o["title"]:
        txt += event(
            0,
            min(o["end"] - o["start"], float(o.get("titleDuration") or 999999)),
            "Title",
            h * o["titleY"] / 100
            if o.get("titleY")
            else (top if top < h else h * 0.75),
            o["title"].upper(),
        )
    if o.get("promo") in sources and o.get("adLabel"):
        at = float(o.get("adTime", 1))
        txt += event(at, at + float(o.get("adLength", 3)), "Sub", h * 0.1, o["adLabel"])
    if o.get("loopText") and o.get("bg"):
        txt += event(
            0,
            o["end"] - o["start"],
            "Sub",
            (h - top) / 2 if o.get("flip") else (h + top) / 2,
            o["loopText"],
        )
    for s, e, t, *timing in o["subs"]:
        lo = max(s, o["start"])
        hi = min(e, o["end"])
        if hi > lo:
            t = (
                " ".join(t.split())
                .replace("\\", "／")
                .replace("{", "(")
                .replace("}", ")")
            )
            for a, b, word in finishing.karaoke(
                t,
                s,
                e,
                o.get("words"),
                o.get("accentWord", "#dafa55"),
                timing[0] if timing else None,
            ):
                if a < hi and b > lo:
                    txt += event(
                        max(a, lo) - o["start"],
                        min(b, hi) - o["start"],
                        "Sub",
                        h * o["y"] / 100,
                        word,
                        True,
                    )
    return txt


def render(o, dest):
    if o.get("promo") in sources and (
        o.get("adFreeze")
        or o.get("adTimes")
        or o.get("adAlign")
        or o.get("adTone") in ("dim", "blur")
        or o.get("adSize") or o.get("manualCuts") or o.get("cleanGaps") or o.get("cleanFillers")
    ):
        return compositor.with_breaks(o, dest, sys.modules[__name__])
    o = compositor.configure(o, sys.modules[__name__])
    fps = 60 if o.get("fps60") else 30
    w, h = {"v": (9, 16), "h": (16, 9), "q": (9, 9)}[o["shape"]]
    k = 80 if o["quality"] == "720" else 120
    w *= k
    h *= k
    top = round(h * o["split"] / 200) * 2 if o["bg"] else h

    path = sources[o["id"]]
    wide = []
    camera_path = []
    if o.get("autoCam"):
        o["camera"] = finishing.follow(path, o["start"], o["end"], 1, True,
                                       track=camera_path if o.get("moveCam11") else None) or o.get(
            "camera"
        )
    if o.get("cinema"):
        o.update(softBars=True, fit="cover")
    points = (
        finishing.follow(
            path, o["start"], o["end"], w / top, wide=wide if o.get("cinema") else None
        )
        if o.get("tracking") or o.get("cinema")
        else []
    )

    def resize(ht, fit, main=True):
        x, y = (
            (float(o.get("cx", 50)) / 100, float(o.get("cy", 50)) / 100)
            if main
            else (0.5, 0.5)
        )
        if fit == "stretch":
            return f"scale={w}:{ht},setsar=1,fps={fps},format=yuv420p"
        if fit == "cover":
            zoom = min(2, max(1, float(o.get("zoom", 100)) / 100)) if main else 1
            if main and points:
                x, y = (
                    finishing.crop_expr(points, 1, x),
                    finishing.crop_expr(points, 2, y),
                )
            zw, zh = round(w * zoom / 2) * 2, round(ht * zoom / 2) * 2
            return f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop={w}:{ht}:(iw-ow)*{x}:(ih-oh)*{y},setsar=1,fps={fps},format=yuv420p"
        if main and o.get("softBars"):
            return f"split[blurred][center];[blurred]scale={w}:{ht}:force_original_aspect_ratio=increase,crop={w}:{ht},boxblur=18:3[back];[center]scale={w}:{ht}:force_original_aspect_ratio=decrease[front];[back][front]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={fps},format=yuv420p"
        return f"scale={w}:{ht}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{ht}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p"

    length = o["end"] - o["start"]
    if length <= 0:
        raise ValueError("Check clip boundaries.")
    args = ["-ss", o["start"], "-t", length, "-i", sources[o["id"]]]
    bounds = finishing.detect_borders(path, o["start"]) if o.get("blackBars") else []
    crop = (
        "crop=" + ":".join(map(str, bounds)) + ","
        if bounds and min(bounds[:2]) > 30
        else ""
    )
    if o.get("autoBlur"):
        crop = compositor.auto_masks(o, sys.modules[__name__]) + crop
    graph = "[0:v]" + crop + resize(top, o["fit"])
    if wide:
        periods = "+".join(f"between(t,{a},{b})" for a, b in wide)
        graph += (
            "[portrait];[0:v]"
            + crop
            + resize(top, "contain")
            + f"[full];[portrait][full]overlay=enable='{periods}'"
        )
    if o["bg"]:
        args += ["-stream_loop", "-1"]
        if o.get("motion") and o.get("finale"):
            visible_end = length
            if o.get("manualCuts"):
                _,kept = finishing.speech_edits(o)
                if kept:
                    visible_end = kept[-1][1]
            o["loopOffset11"] = round((-visible_end) % 4, 4)
            args += ["-ss", o["loopOffset11"]]
        args += ["-i", sources[o["bg"]]]
        graph += (
            "[hi];[1:v]"
            + resize(h - top, o.get("bgFit", "contain"), False)
            + (f",hue=h={float(o.get('loopHue', 0))}" if o.get("loopHue") else "")
            + (
                "[lo];[lo][hi]vstack=shortest=1"
                if o.get("flip")
                else "[lo];[hi][lo]vstack=shortest=1"
            )
        )
    if o.get("camera"):
        x, y, cw, ch = [max(0, min(100, float(v))) / 100 for v in o["camera"]]
        cw, ch = max(0.05, cw), max(0.05, ch)
        x, y = min(1 - cw, x), min(1 - ch, y)
        if camera_path:
            x,y = finishing.crop_expr(camera_path,1,x), finishing.crop_expr(camera_path,2,y)
        camWidth = int(w * finishing.limit(o.get("camWidth", 34), 8, 100) / 200) * 2
        camX = finishing.limit(o.get("camX", 2), 0, 100) / 100
        camY = finishing.limit(o.get("camY", 2), 0, 100) / 100
        camHeight = int(h * finishing.limit(o.get("camHeight", 100), 5, 100) / 200) * 2
        if o.get("camFit") in ("black", "blur"):
            if o["camFit"] == "black":
                layout = f"pad={camWidth}:{camHeight}:(ow-iw)/2:(oh-ih)/2"
            else:
                layout = f"split[cam1][cam2];[cam1]scale={camWidth}:{camHeight}:force_original_aspect_ratio=increase,crop={camWidth}:{camHeight},boxblur=10:2[camBase];[camBase][cam2]overlay=(W-w)/2:(H-h)/2"
        else:
            layout = "null"
        graph += f"[bottom];[0:v]crop=iw*{cw}:ih*{ch}:iw*{x}:ih*{y},scale={camWidth}:{camHeight}:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1,{layout},format=yuv420p[cam];[bottom][cam]overlay=(W-w)*{camX}:(H-h)*{camY}"
    if o.get("blur"):
        bx, by, bw, bh = [max(0, min(100, float(v))) for v in o["blur"]]
        bw, bh = max(16, int(w * bw / 200) * 2), max(16, int(h * bh / 200) * 2)
        bx, by = min(w - bw, int(w * bx / 200) * 2), min(h - bh, int(h * by / 200) * 2)
        graph += f",split=2[base][patch];[patch]crop={bw}:{bh}:{bx}:{by},boxblur=4:3[soft];[base][soft]overlay={bx}:{by}"
    for index, box in enumerate(o.get("masks", [])[:8]):
        graph = compositor.mask(graph, box, w, h, index)
    graph, audio = finishing.graph_filters(graph, args, o, sources, w, h, top, length)
    graph += ",ass=clip.ass:fontsdir=.[out]"
    if o.get("cleanGaps") or o.get("cleanFillers") or o.get("manualCuts"):
        o, ranges = finishing.speech_edits(o)
        if ranges:
            has_audio = audio != "0:a:0?" or bool(production.inspect(path)["tracks"])
            graph, audio = finishing.splice(graph, audio, ranges, has_audio)
    with tempfile.TemporaryDirectory(dir=cache) as wd:
        if o.get("fontId") in sources:
            shutil.copyfile(sources[o["fontId"]], Path(wd) / "custom.ttf")
        (Path(wd) / "clip.ass").write_text(ass(o, w, h, top), encoding="utf8")
        encoding11.encode(sys.modules[__name__], o,
            args
            + [
                "-filter_complex",
                graph,
                "-map",
                "[out]",
                "-map",
                audio,
                "-t",
                length,
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-movflags",
                "+faststart",
                dest,
            ],
            wd,
        )


def choose(name):
    result = window.create_file_dialog(
        webview.FileDialog.SAVE,
        save_filename=name,
        file_types=(name.split(".")[-1].upper() + " (*." + name.split(".")[-1] + ")",),
    )
    if not result:
        return
    p = Path(result if isinstance(result, str) else result[0])
    if p.suffix.lower() != Path(name).suffix:
        raise ValueError("Expected file extension " + Path(name).suffix)
    if p.resolve() in [x.resolve() for x in sources.values()]:
        raise ValueError("Choose a different file name to preserve the original.")
    return p


def download(url, limits=None):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not any(
        parsed.hostname == x or (parsed.hostname or "").endswith("." + x)
        for x in (
            "youtube.com",
            "youtu.be",
            "tiktok.com",
            "twitch.tv",
            "kick.com",
            "vk.com",
            "vkvideo.ru",
        )
    ):
        raise ValueError("Use an HTTPS link to YouTube, TikTok, Twitch, Kick or VK.")
    import yt_dlp

    if limits is not None:
        try:
            a, b = map(float, limits)
        except (ValueError, TypeError, OverflowError):
            raise ValueError("Check timestamps") from None
        if not (0 <= a < b and math.isfinite(b)):
            raise ValueError("Check timestamps")

    folder = Path(tempfile.mkdtemp(dir=cache))
    opts = {
        "outtmpl": str(folder / "source.%(ext)s"),
        "format": "best[ext=mp4][vcodec^=avc]/best[ext=mp4]/best",
        "quiet": True,
        "noplaylist": True,
        "cachedir": False,
        "retries": 1,
        "socket_timeout": 20,
        "no_warnings": True,
        "ffmpeg_location": str(FF),
        "match_filter": lambda info, **kw: "live" if info.get("is_live") else None,
    }
    try:
        if limits is not None:
            from yt_dlp.utils import download_range_func

            opts["download_ranges"] = download_range_func(None, [(a, b)])
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(url, download=True)
            if info.get("is_live") or info.get("live_status") in {"is_live", "post_live", "is_upcoming"}:
                raise ValueError("Recording not ready")
            p = Path(y.prepare_filename(info))
            if p.is_file():
                return [add(p), info.get("title", "Video")]
    except Exception:
        pass
    shutil.rmtree(folder, ignore_errors=True)
    raise ValueError("Cannot fetch the recording. Try a local file instead.")


prefs_lock = threading.Lock()


captures = {}
capture_lock = threading.Lock()


def stop_all():
    for item in list(captures.values()):
        item.stop()


class Api(advanced.Features):
    def gallery(self):
        return motions

    def endings(self, ids):
        paths = [sources[k] for k in ids]
        return discovery.openings(paths,[max(0,int(production.inspect(p)["duration"])-240) for p in paths])

    def intro(self, ids):
        return discovery.openings([sources[k] for k in ids])

    def speech_range(self, id, a, b, lang):
        return discovery.captions(sources[id], a, b, lang)

    def stream_probe(self, url):
        return production.probe_live(url)

    def is_live(self, url):
        return self.stream_probe(url) == "online"

    def install_models(self, names):
        def progress(i, j, n, done, total):
            fraction = (i + (j + (done / total if total else 0)) / n) / len(names)
            window.evaluate_js(f"analysisStep({int(fraction * 1000)},1000)")

        production.install(names, progress)
        return self.config()

    def destination(self):
        choice = window.create_file_dialog(webview.FileDialog.FOLDER)
        if choice:
            return str(Path(choice[0]))

    def directory(self):
        choice = window.create_file_dialog(webview.FileDialog.FOLDER)
        if choice:
            return [
                [add(f), f.name]
                for f in sorted(Path(choice[0]).iterdir())
                if f.is_file() and f.suffix.lower() in production.VIDEO
            ]

    def inspect(self, id):
        return production.inspect(sources[id])

    def prepare(self, id, audio):
        src = sources[id]
        tracks=production.inspect(src)["tracks"]
        audio=int(audio)
        if audio<0 or audio>=max(1,len(tracks)):
            raise ValueError("Нет такой аудиодорожки / Invalid audio track")
        target = cache / (secrets.token_hex(12) + ".mp4")
        args = [
            "-i",
            src,
            "-map",
            "0:v:0",
            "-map",
            f"0:a:{audio}" if tracks else "0:a:0?",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            target,
        ]
        ff(args)
        return add(target)

    def strip(self, id, start, end):
        return production.helpers(sources[id], start, end, ff, False)

    def waveform(self, id, start, end):
        return production.helpers(sources[id], start, end, ff, True)

    def start_stream(self, url, seconds, minutes, options, chat=None):
        with capture_lock:
            if any(x.url == url and x.status != "done" for x in captures.values()):
                raise ValueError("Recording in progress")
            path = production.stream_folder(settings.read().get("output"))
            capture = production.Capture(path, url, seconds, minutes, options, add)
            capture.encoder = settings.read().get("advanced", {}).get("encoder11", "auto")
            if chat:
                capture.chat = sharing.Chat(**chat)
            name = secrets.token_hex(8)
            captures[name] = capture
            capture.thread.start()
            return [name, str(path)]

    def stream_status(self, name):
        item = captures[name]
        result = item.poll()
        if result["status"] == "done":
            with capture_lock:
                captures.pop(name, None)
        return result

    def stop_stream(self, name):
        if name in captures:
            captures[name].stop()

    def share(self, opts, service, token, title, recipient, when, options=None):
        # Keep a complete local copy if the platform does not confirm delivery.
        root = Path(settings.read().get("output") or Path.home() / "Videos" / "ClipForge")
        root.mkdir(parents=True,exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix="Transfer-", dir=root))
        target = folder / "clip.mp4"
        caption = folder / "caption.txt"
        try:
            render(opts,target)
            text = str(title or "") + "\n\n" + str((options or {}).get("description",""))
            caption.write_text(text.strip(),encoding="utf8")
        except Exception:
            if not target.exists() and not caption.exists():
                folder.rmdir()
            raise
        try:
            result = sharing.upload(target,service,token,title,recipient,when,options)
        except Exception:
            message = "Delivery unconfirmed. Verify before retrying. MP4 + TXT: " if settings.read().get("locale")=="en" else "Отправка не подтверждена. Перед повтором проверьте публикацию. MP4 и TXT: "
            raise ValueError(message + str(folder)) from None
        try:
            target.unlink()
            caption.unlink()
            folder.rmdir()
        except OSError:
            pass
        return result

    def open_output(self):
        path = Path(
            settings.read().get("output") or Path.home() / "Videos" / "ClipForge"
        )
        if path.is_dir():
            os.startfile(str(path))
            return True
        return False

    def install_app(self):
        if not getattr(sys, "frozen", False):
            raise ValueError("EXE only")
        dest = settings.ROOT / release.EXE
        dest.parent.mkdir(exist_ok=True, parents=True)
        if dest.resolve() != Path(sys.executable).resolve():
            with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
                staged = Path(stage) / dest.name
                shutil.copyfile(sys.executable, staged)
                staged.replace(dest)
        menu = (
            Path(os.environ["APPDATA"])
            / "Microsoft/Windows/Start Menu/Programs/ClipForge.lnk"
        )
        menu.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:CF_MENU);$s.TargetPath=$env:CF_APP;$s.Save()",
            ],
            env=dict(os.environ, CF_APP=str(dest), CF_MENU=str(menu)),
            check=True,
            creationflags=0x08000000,
        )
        advanced.refresh_startup(dest)
        return str(dest)

    def save_project(self, project):
        target = choose("ClipForge.json")
        if target:
            stored={}
            def keep(path):
                if path not in stored:
                    stored[path]=storage.persist(path,target,cache,project.get("portable",False))
                return stored[path]
            payload = dict(
                version=1,
                items=project["items"],
                cues=project["cues"],
                options=project["options"],
            )
            payload["files"] = {}
            for style in [payload["options"]] + [
                m.get("style") or {} for m in payload["items"]
            ]:
                for kind in ["promo", "logo", "fontId"]:
                    key = style.get(kind)
                    if key and key in sources:
                        payload["files"][key] = keep(sources[key])
            if project.get("background") and project["background"] != rings:
                source_bg = sources[project["background"]]
                if source_bg.parent == ROOT / "motion":
                    payload["motion"] = source_bg.stem
                else:
                    payload["background"] = keep(source_bg)
            for item in payload["items"]:
                source = sources[item["id"]]
                item["path"] = keep(source)
            settings.atomic(target,json.dumps(payload,ensure_ascii=False))
            return str(target)

    def load_project(self):
        choice = window.create_file_dialog(
            webview.FileDialog.OPEN, file_types=("ClipForge (*.json)",)
        )
        if not choice:
            return
        data = json.loads(Path(choice[0]).read_text("utf8"))
        if data.get("version") != 1:
            raise ValueError("Invalid project")
        located={}
        def locate(value,allowed):
            if value not in located:
                located[value]=storage.locate(value,Path(choice[0]),window,webview.FileDialog.OPEN,allowed)
            if located[value].suffix.lower() not in allowed:
                raise ValueError("Wrong media type")
            return located[value]
        if data.get("background"):
            data["background"]=add(locate(data["background"],production.VIDEO))
        if data.get("motion") in motions:
            data["background"] = motions[data["motion"]]
        attachments = {}
        for style in [data["options"]] + [m.get("style") or {} for m in data["items"]]:
            for kind in ["promo", "logo", "fontId"]:
                key = style.get(kind)
                if not key:
                    continue
                allowed = (
                    {".ttf", ".otf"}
                    if kind == "fontId"
                    else {".jpg", ".png", ".jpeg", ".gif"} | production.VIDEO
                )
                path=locate(data.get("files",{}).get(key,""),allowed)
                if key not in attachments:
                    attachments[key] = add(path)
                style[kind] = attachments[key]
        mapping = {}
        for item in data["items"]:
            path=locate(item.pop("path"),production.VIDEO)
            if item["id"] not in mapping:
                mapping[item["id"]] = add(path)
            item["id"] = mapping[item["id"]]
        data["cues"] = {mapping[k]: v for k, v in data["cues"].items() if k in mapping}
        return data

    def config(self):
        advanced.configure(settings.read())
        ast, face = perception.paths()
        return dict(
            prefs=settings.read(),
            portable=bool(getattr(sys, "frozen", False)),
            ast=bool(ast),
            face=bool(face),
            large=any(engine.valid(p) for p in engine.models),
            speech=bool(engine.model_dir()),
            small=engine.valid(engine.small_path),
            e5=bool(semantic.path("e5")),
            clip=bool(semantic.path("clip")),
        )

    def save_config(self, data):
        with prefs_lock:
            settings.save(data)
            advanced.configure(data)

    def frame(self, id, start, end, sw, sh, ratio):
        return perception.focus(sources[id], start, end, sw, sh, ratio)

    def chrome(self, command):
        if command == "close":
            window.destroy()
        elif command == "min":
            window.minimize()
        elif command == "max":
            window.restore() if maximized.is_set() else window.maximize()

    def resize_frame(self, w, h):
        window.resize(max(920, min(int(w), 7680)), max(620, min(int(h), 4320)))

    def model(self, pick=False):
        if pick:
            choice = window.create_file_dialog(webview.FileDialog.FOLDER)
            if choice:
                path = Path(choice[0])
                if not engine.valid(path):
                    raise ValueError(
                        "Choose a faster-whisper folder with model.bin, tokenizer.json and config.json."
                    )
                engine.models.insert(0, path)
        p = engine.model_dir()
        return p.name if p else ""

    def release(self):
        semantic.release()
        perception.weights.cache_clear()
        perception.yunet.cache_clear()
        with engine.lock:
            engine._load.cache_clear()

    def offline(self, id, start, end, lang):
        if end - start > 421 or end <= start:
            raise ValueError("Invalid range.")
        return engine.transcribe(sources[id], start, end, lang)

    def detect(self, id, start, end, options, cues):
        from intelligence import stage_progress
        index, count = options.pop("batch", (0, 1))
        options["progress"] = stage_progress(
            lambda n, total: window.evaluate_js(f"analysisStep({int(n)},{int(total)})"),
            int(index), int(count)
        )
        try:
            return discovery.find(sources[id], start, end, options, cues)
        finally:
            if engine.low_memory:
                semantic.release()

    def folder(self):
        base = settings.read().get("output")
        paths = (
            [base]
            if base and Path(base).is_dir()
            else window.create_file_dialog(webview.FileDialog.FOLDER)
        )
        if not paths:
            return
        target = Path(tempfile.mkdtemp(prefix="ClipForge-", dir=paths[0]))
        name = secrets.token_hex(8)
        batches[name] = target
        return [name, str(target)]

    def export_part(self, token, index, o):
        target = batches[token] / ("Clip-%02d.mp4" % int(index))
        stage = target.with_suffix(".partial.mp4")
        try:
            render(o, stage)
            stage.rename(target)
            library6.log_export(target)
        finally:
            stage.unlink(missing_ok=True)

    def pick(self):
        r = window.create_file_dialog(
            webview.FileDialog.OPEN,
            file_types=("Video (*.mp4;*.webm;*.mov;*.m4v;*.mkv;*.ts;*.avi)",),
        )
        if r:
            return [add(r[0]), Path(r[0]).name]

    def source_moment(self, url, seconds):
        import webbrowser
        u = urllib.parse.urlsplit(url)
        if u.scheme != "https" or u.netloc.lower().removeprefix("www.") not in {
                "youtube.com","youtu.be","twitch.tv","kick.com","vk.com","vkvideo.ru","tiktok.com","m.youtube.com","vm.tiktok.com"}:
            raise ValueError("Invalid source URL")
        t = str(max(0,int(seconds)))
        args = urllib.parse.parse_qs(u.query)
        if u.hostname.endswith(("youtube.com","youtu.be","twitch.tv")):
            args["t"] = [t+"s"]
        elif u.hostname.endswith(("vk.com","vkvideo.ru")):
            args["t"] = [t]
        return webbrowser.open(u._replace(query=urllib.parse.urlencode(args,doseq=True),fragment="").geturl())

    def restart_update(self):
        if not getattr(sys,"frozen",False):
            raise ValueError("EXE only")
        if release.check(True) != release.VERSION and library6.install_update():
            window.destroy()
            return True
        return False

    def issue_log(self):
        path = settings.ROOT/"issues.log"
        if path.is_file():
            return path.read_text("utf8").splitlines()[-100:]
        return []

    def log_issue(self, area):
        import time
        if area not in ("media","analysis","delivery","editor"):
            return
        with prefs_lock:
            line = time.strftime("%Y-%m-%d %H:%M")+" · "+release.VERSION+" · "+area
            settings.atomic(settings.ROOT/"issues.log","\n".join([*self.issue_log()[-99:],line]))

    def pending_analysis(self):
        return library6.destination("analysis").is_file()

    def replay_chat(self, key):
        return archives.youtube_chat(key)

    def archive_feed(self, url):
        return archives.feed(url)

    def archive_video(self, url, key, height=1080):
        return archives.fetch(url, key, sys.modules[__name__], height)

    def encoder_status(self):
        return {"available": [k for k in encoding11.NAMES if encoding11.probe(FF, k)], "last": encoding11.last}

    def cut_timeline(self, opts):
        return compositor.timeline(opts)

    def channel_video(self, key):
        if not re.fullmatch(r"[-\w]{11}", key, re.ASCII):
            raise ValueError("Invalid video")
        folder = (
            Path(settings.read().get("output") or Path.home() / "Videos" / "ClipForge")
            / "Channels"
        )
        folder.mkdir(exist_ok=True, parents=True)
        for file in folder.glob(key + ".*"):
            if file.is_file() and file.suffix.lower() in production.VIDEO:
                return [add(file), key]
        ident, name = download("https://www.youtube.com/watch?v=" + key)
        path = sources[ident]
        if path.suffix.lower() not in production.VIDEO:
            raise ValueError("Invalid video format")
        dest = folder / (key + path.suffix)
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            staged = Path(temp) / dest.name
            shutil.copyfile(path, staged)
            staged.rename(dest)
        sources[ident] = dest
        return [ident, name]

    def link(self, url, limits=None):
        return download(url, limits)

    def transcribe(self, id, s, e, lang, key, profile):
        if e - s > 421 or e <= s:
            raise ValueError("Invalid audio duration.")
        audio = ff(
            [
                "-ss",
                s,
                "-i",
                sources[id],
                "-t",
                e - s,
                "-vn",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-c:a",
                "flac",
                "-f",
                "flac",
                "pipe:1",
            ]
        )
        return providers.recognize(audio, s, e, lang, profile, key)

    def highlight(self, lines, key, prompt, profile):
        return providers.highlight(lines, profile, key, prompt)

    def export(self, o):
        target = choose("ClipForge.mp4")
        if not target:
            return
        with tempfile.NamedTemporaryFile(
            dir=target.parent, suffix=".mp4", delete=False
        ) as t:
            stage = Path(t.name)
        try:
            render(o, stage)
            os.replace(stage, target)
            library6.log_export(target)
            return str(target)
        finally:
            stage.unlink(missing_ok=True)

    def save_srt(self, text):
        target = choose("ClipForge.srt")
        if target:
            settings.atomic(target,text,"utf-8-sig")
            return str(target)


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        try:
            if release.VERSION not in home() or not all(sources[k].is_file() for k in motions.values()):
                raise ValueError("Missing resources")
            if "function scanTask11(" not in home():
                raise ValueError("Missing 1.1 tools")
            hits = Api().detect(rings, 0, 2, dict(mode="count", seconds=1, limit=2, batch=[0, 2]), [])
            if [r[:2] for r in hits] != [[0, 1], [1, 2]]:
                raise ValueError("Clip search failed")
            sample=dict(id=rings,quality="720",shape="v",start=0,end=1,split=55,fit="cover",bg=motions["orbit"],title="",subs=[],size=6,color="#ffdd00",font="Arial",stroke=4,y=75)
            sample.update(bg=motions["drop"],finale=True,manualCuts=[[.2,.4]])
            render(sample,cache/"smoke.mp4")
            if production.inspect(cache/"smoke.mp4")["height"]!=1280:
                raise ValueError("Wrong render")
        except Exception:
            import traceback
            Path("smoke-error.log").write_text(traceback.format_exc(),encoding="utf8")
            sys.exit(1)
        sys.exit(0)
    if "--self-test" in sys.argv:
        import traceback

        try:
            ast, face = perception.paths()
            sample_path = Path(sys.argv[sys.argv.index("--self-test") + 1]).resolve()
            if ast:
                audio = ff(
                    [
                        "-i",
                        sample_path,
                        "-ar",
                        "16000",
                        "-ac",
                        "1",
                        "-f",
                        "f32le",
                        "pipe:1",
                    ]
                )
                assert (
                    perception.classify(perception.np.frombuffer(audio, "<f"), ast)[
                        "Speech"
                    ]
                    > 0.15
                )
            if face:
                perception.focus(ROOT / "rings.mp4", 0, 1, 960, 960, 0.6)
            if semantic.path("e5"):
                assert semantic.sentence("query: car").size == 384
            if semantic.path("clip"):
                assert semantic.vector("a red picture").size == 512
                for _, frame in semantic.frames(ROOT / "rings.mp4", 0, 1, 1):
                    assert semantic.model("clip").clip(frame).size == 512
            semantic.release()
            assert len(motions) == len(compositor.LOOPS) and all(
                sources[k].is_file() for k in motions.values()
            )
            assert "process6(" in home()
            test = engine.transcribe(sample_path, 0, 10, "ru")
            assert len(test) >= 8, test
            sample = dict(
                id=rings,
                fps60=True,
                bg=motions["orbit"],
                quality="720",
                shape="v",
                split=55,
                fit="cover",
                start=0,
                end=2,
                title="",
                subs=test,
                size=6,
                color="#ffdd00",
                font="Arial",
                stroke=4,
                y=75,
            )
            render(sample, cache / "test.mp4")
            assert (cache / "test.mp4").stat().st_size > 10000
        except Exception:
            with open("clipforge-selftest.log", "x", encoding="utf8") as log:
                traceback.print_exc(file=log)
            sys.exit(1)
        sys.exit(0)
    if "--install-update" in sys.argv and getattr(sys, "frozen", False):
        Api().install_app()
        (settings.ROOT/"updates"/"ready.json").unlink(missing_ok=True)
    elif settings.read().get("advanced", {}).get("updates"):
        try:
            if library6.install_update():
                sys.exit(0)
        except Exception:
            pass
    webview.settings["ALLOW_FILE_URLS"] = False
    maximized = threading.Event()
    window = webview.create_window(
        "ClipForge "+release.VERSION,
        app,
        frameless=True,
        easy_drag=False,
        js_api=Api(),
        width=1260,
        height=825,
        min_size=(920, 620),
        background_color="#101115",
    )
    window.events.loaded += advanced.register_drop
    window.events.closed += stop_all
    window.events.maximized += maximized.set
    window.events.restored += maximized.clear
    webview.start(gui="edgechromium", private_mode=True)
