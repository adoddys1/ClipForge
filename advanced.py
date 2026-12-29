"""Desktop integrations and private recovery state."""

import sys, os, time, threading, subprocess, ctypes, shutil, json, hashlib, re
import urllib.request
from pathlib import Path
import webview, engine, settings, production, finishing, perception, semantic

import connections, banner, library6

app = None


def configure(prefs):
    opts = prefs.get("advanced") or {}
    engine.device_mode = opts.get("device", "auto")
    engine.low_memory = opts.get("low", False)
    engine.small = prefs.get("features", {}).get("small", False)


def dropped(event):
    files = event.get("dataTransfer", {}).get("files", [])
    rows = []
    for f in files:
        path = Path(f.get("pywebviewFullPath") or "")
        if path.is_file() and path.suffix.lower() in production.VIDEO:
            rows.append([app.add(path), path.name])
    if rows:
        app.window.evaluate_js("void ingest(" + json.dumps(rows) + ")")


def register_drop():
    app.window.dom.document.events.drop += dropped


lock = threading.Lock()
awake = threading.Event()


def keep_awake():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    while awake.is_set():
        time.sleep(1)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


def powershell(cmd, env={}):
    return subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd],
        creationflags=0x08000000,
        capture_output=True,
        env={**os.environ, **env},
        timeout=35,
    )


def snapshot(data):
    files = {}
    slot = data.pop("slot", "recovery")
    if slot == "new":
        slot = "draft-" + os.urandom(8).hex()
    dst = library6.destination(slot)
    if slot == "publishing" and any("token" in plan for plan in data.get("plans", [])):
        raise ValueError("Credentials cannot be saved")
    for m in (
        data["items"]
        + data["queue"]
        + [data["options"], {"bg": data.get("background")}]
        + [i.get("style") or {} for i in data["items"]]
    ):
        for k in ["id", "bg", "promo", "logo", "fontId"]:
            token = m.get(k)
            if token and token in app.sources:
                files[token] = app.sources[token]
    root = settings.ROOT / "drafts"
    root.mkdir(exist_ok=True, parents=True)
    for k, file in files.items():
        if not re.fullmatch("[a-f0-9]{36}", k):
            raise ValueError("Invalid media ID")
        if file.is_relative_to(app.cache):
            if not data.get("keep"):
                return False
            target = root / (k + file.suffix)
            if not target.exists():
                tmp = target.with_suffix(".partial")
                shutil.copyfile(file, tmp)
                tmp.replace(target)
            files[k] = target
    data["files"] = {
        k: (
            "@builtin"
            if v == app.sources[app.rings]
            else "@motion/" + v.stem
            if v.parent == app.ROOT / "motion"
            else str(v)
        )
        for k, v in files.items()
    }
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), "utf8")
    tmp.replace(dst)
    return True


def notify():
    powershell("""Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
$n=New-Object Windows.Forms.NotifyIcon; $n.Icon=[Drawing.SystemIcons]::Information; $n.Visible=$true
$n.ShowBalloonTip(3000,'ClipForge','Export finished',[Windows.Forms.ToolTipIcon]::Info); Start-Sleep 4; $n.Dispose()""")


class Features(library6.Library):
    def login(self, service, client, secret, port):
        return connections.authorize(service, client, secret, port)

    def account(self, service, token):
        if service not in ("telegram", "tiktok"):
            raise ValueError("Unknown service")
        return connections.check(service, token)

    def banner(self, id, instant):
        return banner.detect(app.sources[id], instant, powershell)

    def equipment(self):
        return engine.device_used

    def track_camera(self, id, a, b, ratio, cam):
        return finishing.follow(app.sources[id], a, b, ratio, cam)

    def test_render(self, o):
        o["end"] = min(o["end"], o["start"] + 8)
        path = app.cache / (os.urandom(8).hex() + ".mp4")
        app.render(o, path)
        return app.add(path)

    def attach(self, kind):
        ext = {
            "logo": "*.png;*.jpg;*.jpeg",
            "promo": "*.png;*.jpg;*.gif;*.mov;*.webm;*.mp4",
            "font": "*.ttf;*.otf",
        }[kind]
        choice = app.window.create_file_dialog(
            webview.FileDialog.OPEN, file_types=(f"File ({ext})",)
        )
        if choice:
            path = Path(choice[0])
            return [
                app.add(path),
                finishing.font_name(path) if kind == "font" else path.name,
            ]

    def loop(self, kind):
        if kind == "rings":
            return app.rings
        expr = {
            "plasma": "geq=r=128+127*sin(X/33+T):g=90+89*sin(Y/52+2*T):b=135+115*sin((X+Y)/45+3*T)",
            "tunnel": "geq=r=105+100*sin(hypot(X-240\\,Y-240)/12-4*T):g=80+76*cos(X/42+T):b=150+90*cos(hypot(X-240\\,Y-240)/8-4*T)",
        }[kind]
        dst = app.cache / (kind + ".mp4")
        if not dst.exists():
            app.ff(
                [
                    "-f",
                    "lavfi",
                    "-i",
                    "color=black:s=480x480:r=24:d=6.283",
                    "-vf",
                    "format=gbrp," + expr + ",format=yuv420p",
                    "-preset",
                    "ultrafast",
                    "-c:v",
                    "libx264",
                    dst,
                ]
            )
        return app.add(dst)

    def protect_sleep(self, on):
        if on and not awake.is_set():
            awake.set()
            threading.Thread(target=keep_awake, daemon=True).start()
        elif not on:
            awake.clear()

    def finish_queue(self, action, notification):
        awake.clear()
        if notification:
            threading.Thread(target=notify, daemon=True).start()
        if action == "close":
            app.window.destroy()
        elif action == "sleep":
            ctypes.windll.powrprof.SetSuspendState(False, False, False)
        elif action == "shutdown":
            subprocess.Popen(
                ["shutdown.exe", "/s", "/t", "0"], creationflags=0x08000000
            )

    def autostart(self, on):
        import winreg

        if not getattr(sys, "frozen", False):
            raise ValueError("Install the EXE first")
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        ) as key:
            if on:
                winreg.SetValueEx(
                    key, "ClipForge", 0, winreg.REG_SZ, '"' + sys.executable + '"'
                )
            else:
                try:
                    winreg.DeleteValue(key, "ClipForge")
                except FileNotFoundError:
                    pass

    def update_check(self, download=False):
        with urllib.request.urlopen(
            "https://api.github.com/repos/adoddys1/ClipForge/releases", timeout=12
        ) as res:
            releases = json.load(res)
        for rel in releases:
            m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)(?:-beta)?", rel["tag_name"])
            if not m or tuple(map(int, m.groups())) <= (0, 6, 0):
                continue
            for a in rel["assets"]:
                url = a["browser_download_url"]
                if not re.fullmatch(
                    r"ClipForge-[0-9.]+\.exe", a["name"]
                ) or not url.startswith(
                    "https://github.com/adoddys1/ClipForge/releases/download/"
                ):
                    continue
                if not download:
                    return rel["tag_name"]
                folder = settings.ROOT / "updates"
                folder.mkdir(exist_ok=True, parents=True)
                dest = folder / a["name"]
                part = dest.with_suffix(".tmp")
                with urllib.request.urlopen(url, timeout=60) as r, part.open("wb") as f:
                    shutil.copyfileobj(r, f)
                with part.open("rb") as f:
                    if (
                        "sha256:" + hashlib.file_digest(f, "sha256").hexdigest()
                        != a["digest"]
                    ):
                        raise ValueError("Update checksum mismatch")
                part.replace(dest)
                library6.write(folder / "ready.json", {"name": dest.name})
                return str(dest)
        return "0.6.0"

    def snapshot(self, data):
        with lock:
            return snapshot(data)

    def resume(self, slot="recovery"):
        dst = library6.destination(slot)
        if not dst.is_file():
            return None
        data = json.loads(dst.read_text("utf8"))
        for key, s in data["files"].items():
            p = (
                app.sources[app.rings]
                if s == "@builtin"
                else app.sources[app.motions[s[8:]]]
                if s.startswith("@motion/")
                else Path(s)
            )
            if (
                not re.fullmatch("[a-f0-9]{36}", key)
                or p.suffix.lower()
                not in production.VIDEO
                | {".jpg", ".jpeg", ".png", ".gif", ".otf", ".ttf"}
                or not p.is_file()
            ):
                raise ValueError("Missing recovery media")
            app.sources[key] = p
        return data

    def cache_report(self, days=-1):
        root = settings.ROOT / "drafts"
        with lock:
            dst = root / "recovery.json"
            protected = set()
            for doc in root.glob("*.json"):
                protected.update(
                    json.loads(doc.read_text("utf8")).get("files", {}).values()
                )
            total = 0
            if root.is_dir():
                for p in root.iterdir():
                    if (
                        not re.fullmatch(r"[a-f0-9]{36}\.[a-zA-Z0-9]+", p.name)
                        or p.is_symlink()
                        or p in app.sources.values()
                        or str(p) in protected
                    ):
                        continue
                    if (
                        days in (0, 7, 30, 90)
                        and time.time() - p.stat().st_mtime > days * 86400
                    ):
                        p.unlink()
                    else:
                        total += p.stat().st_size
            return {
                "unused": round(total / 1048576, 1),
                "free": round(shutil.disk_usage(app.cache).free / 2**30, 1),
                "recovery": dst.is_file(),
            }

    def health(self, id):
        data = {
            "version": "0.6",
            **library6.diagnostics(),
            "FFmpeg": app.FF.is_file(),
            "Whisper": bool(engine.model_dir()),
            "Whisper device": engine.device_used,
            "CLIP": bool(semantic.path("clip")),
            "E5": bool(semantic.path("e5")),
            "AST": bool(perception.paths()[0]),
            "YuNet": bool(perception.paths()[1]),
        }
        if id:
            meta = production.inspect(app.sources[id])
            data.update(
                width=meta["width"],
                height=meta["height"],
                seconds=round(meta["duration"], 2),
                audio_tracks=len(meta["tracks"]),
            )
        return data

    def report(self, id):
        target = app.choose("ClipForge-diagnostics.txt")
        if target:
            target.write_text(json.dumps(self.health(id), indent=2), "utf8")
            return str(target)
