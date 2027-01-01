import storage,release
"""Desktop integrations and private recovery state."""

import sys, os, time, threading, subprocess, ctypes, shutil, json, hashlib, re
import urllib.request, urllib.error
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
    if dst.exists() and slot=="analysis":
        old = storage.draft(dst)
        if (old.get("analysis") or {}).get("taskId11") != (data.get("analysis") or {}).get("taskId11"):
            old["name"] = "⏸ " + str((old.get("items") or [{}])[0].get("name","Analysis"))
            library6.write(library6.destination("draft-"+os.urandom(8).hex()),old)
    if dst.exists() and slot=="recovery":
        try:
            old=storage.draft(dst)
        except (ValueError,OSError):
            pass
        else:
            library6.write(dst.with_suffix(".bak"),old)
    settings.atomic(dst,json.dumps(data,ensure_ascii=False))
    return True


def notify():
    powershell("""Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
$n=New-Object Windows.Forms.NotifyIcon; $n.Icon=[Drawing.SystemIcons]::Information; $n.Visible=$true
$n.ShowBalloonTip(3000,'ClipForge','Export finished',[Windows.Forms.ToolTipIcon]::Info); Start-Sleep 4; $n.Dispose()""")


def _set_startup_target(key, path):
    import winreg
    winreg.SetValueEx(key, "ClipForge", 0, winreg.REG_SZ, f'"{path}"')


def refresh_startup(path):
    """Retarget an existing opt-in entry without enabling a disabled one."""
    import winreg
    if not settings.read().get("advanced", {}).get("startup"):
        return
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE
        ) as key:
            winreg.QueryValueEx(key, "ClipForge")
            _set_startup_target(key, path)
    except FileNotFoundError:
        pass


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
        if o.get("manualCuts"):
            _, kept = finishing.speech_edits(o)
            if kept:
                o["start"] += kept[0][0]
                if kept[0][0] and o.get("promo"):
                    import compositor
                    times = compositor.moments(dict(o,start=o["start"]-kept[0][0]))
                    o["adTimes"] = ",".join(str(max(0,t-kept[0][0])) for t in times) or "-1"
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
            name = finishing.font_name(path) if kind == "font" else path.name
            return [app.add(path), name]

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
                _set_startup_target(key, sys.executable)
            else:
                try:
                    winreg.DeleteValue(key, "ClipForge")
                except FileNotFoundError:
                    pass

    def update_check(self, download=False):
        return release.check(download)

    def snapshot(self, data):
        with lock:
            return snapshot(data)

    def resume(self, slot="recovery"):
        dst = library6.destination(slot)
        data=storage.restore(dst)
        if data is None:
            return None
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
            broken=False
            for doc in [*root.glob("*.json"),*root.glob("*.bak")]:
                try:
                    protected.update(storage.draft(doc)["files"].values())
                except (ValueError,OSError):
                    broken=True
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
                        not broken and days in (0, 7, 30, 90)
                        and time.time() - p.stat().st_mtime > days * 86400
                    ):
                        p.unlink()
                    else:
                        total += p.stat().st_size
            return {
                "unused": round(total / 1048576, 1),
                "free": round(shutil.disk_usage(app.cache).free / 2**30, 1),
                "recovery": storage.restore(dst) is not None, "broken":broken,
            }

    def style_pack(self):
        url = f"https://raw.githubusercontent.com/{release.REPO}/main/styles.json"
        try:
            with urllib.request.urlopen(url,timeout=12) as res:
                raw = res.read(32769)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return []
            raise
        if len(raw)>32768:
            raise ValueError("Style pack too large")
        rows = json.loads(raw)
        if not isinstance(rows,list) or len(rows)>50:
            raise ValueError("Invalid style pack")
        for r in rows:
            if not isinstance(r,dict) or set(r)!={"name","shape","color","size","y","stroke"}:
                raise ValueError("Invalid template fields")
            if not isinstance(r["name"],str) or not 1<=len(r["name"])<=48 or r["shape"] not in ["v","q","h"]:
                raise ValueError("Invalid template")
            if not isinstance(r["color"],str) or not re.fullmatch("#[0-9a-fA-F]{6}",r["color"]):
                raise ValueError("Invalid color")
            for key,lo,hi in [("size",3,12),("y",5,95),("stroke",0,8)]:
                if type(r[key]) is not int or not lo<=r[key]<=hi:
                    raise ValueError("Invalid size")
        return rows

    def health(self, id):
        data = {
            "version": release.VERSION,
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
