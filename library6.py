"""Local history and recovery. No provider credentials are written to disk."""

import hashlib, json, os, re, secrets, shutil, sys, threading, time, platform, webbrowser
from pathlib import Path
import settings, perception, broadcast, intelligence, sharing

mutex = threading.RLock()


def root():
    return settings.ROOT / "drafts"


def destination(name):
    if not re.fullmatch(r"(?:recovery|analysis|publishing|draft-[a-f0-9]{16})", name):
        raise ValueError("Invalid draft")
    return root() / (name + ".json")


def write(file, data):
    with mutex:
        file.parent.mkdir(parents=True, exist_ok=True)
        temp = file.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False), "utf8")
        temp.replace(file)


def read(file, fallback):
    try:
        return json.loads(file.read_text("utf8"))
    except (OSError, ValueError):
        return fallback


def fingerprint(path):
    digest = hashlib.sha256(str(path.stat().st_size).encode())
    with path.open("rb") as f:
        for pos in (0, path.stat().st_size // 2, max(0, path.stat().st_size - 65536)):
            f.seek(pos)
            digest.update(f.read(65536))
    return digest.hexdigest()


def export_history():
    entries = read(settings.ROOT / "exports.json", [])
    if not isinstance(entries, list):
        return []
    return [p for p in entries if isinstance(p, str) and p.lower().endswith(".mp4") and "\x00" not in p]


def log_export(path):
    try:
        file = settings.ROOT / "exports.json"
        with mutex:
            write(
                file,
                ([str(path)] + [p for p in export_history() if p != str(path)])[:150],
            )
    except OSError:
        pass


def install_update():
    import release
    return release.install()


def move_models(folder):
    folder = Path(folder).resolve() / "ClipForge"
    old = perception.MODEL.resolve()
    if folder.is_relative_to(old) or old.is_relative_to(folder):
        raise ValueError("Select another folder")
    folder.mkdir(exist_ok=True, parents=True)
    new = folder / "models"
    if new.exists():
        raise ValueError("Choose an empty destination")
    if old.exists():
        for p in old.rglob("*"):
            if p.is_symlink() or p.is_junction():
                raise ValueError("Links are not supported")
        shutil.copytree(old, new)
        for src in old.rglob("*"):
            if src.is_file():
                with src.open("rb") as f, (new / src.relative_to(old)).open("rb") as g:
                    if (
                        hashlib.file_digest(f, "sha256").digest()
                        != hashlib.file_digest(g, "sha256").digest()
                    ):
                        raise ValueError("Copy failed")
    else:
        new.mkdir()
    if getattr(sys, "frozen", False):
        import release
        exe = folder / release.EXE
        with Path(sys.executable).open("rb") as src, exe.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    write(settings.ROOT / "location.json", str(new))
    return str(folder)


def diagnostics():
    from advanced import powershell

    import ctypes
    memory = (ctypes.c_ulonglong * 8)()
    memory[0] = ctypes.sizeof(memory)
    ram = round(memory[1]/2**30, 1) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)) else None
    result = dict(
        ramGB=ram,
        windows=platform.platform(),
        processor=platform.processor(),
        threads=os.cpu_count(),
        storage=str(perception.MODEL.drive),
        freeGB=round(shutil.disk_usage(settings.ROOT.parent).free / 2**30, 1),
    )
    try:
        result["gpu"] = (
            powershell(
                "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"
            )
            .stdout.decode("utf8", "replace")
            .strip()
        )
    except Exception:
        pass
    return result


class Library:
    def channel_feed(self, url):
        return broadcast.uploads(url)

    def matches(self, lines, phrase):
        return list(intelligence.occurrences(lines, phrase))[:500]

    def prior(self, id, add=None):
        import advanced

        key = fingerprint(advanced.app.sources[id])
        file = settings.ROOT / "cuts.json"
        with mutex:
            db = read(file, {})
            if add is not None:
                db[key] = (db.get(key, []) + add)[-10000:] if add else []
                write(file, db)
            return db.get(key, [])

    def shelf(self):
        items = []
        for file in sorted(
            root().glob("draft-*.json"), key=lambda f: -f.stat().st_mtime
        ):
            doc = read(file, {})
            if isinstance(doc,dict) and isinstance(doc.get("items"),list):
                items.append(
                    [
                        file.stem,
                        doc.get("name", "Draft"),
                        len(doc.get("items", [])),
                        int(file.stat().st_mtime),
                    ]
                )
        exports = [p for p in export_history() if Path(p).is_file()]
        return dict(
            drafts=items,
            exports=exports,
            analysis=destination("analysis").is_file(),
            publishing=destination("publishing").is_file(),
        )

    def open_export(self, path):
        import advanced

        if path not in self.shelf()["exports"]:
            raise ValueError("Export not found")
        return [advanced.app.add(path), Path(path).name]

    def forget_draft(self, name):
        import advanced

        with advanced.lock:
            destination(name).unlink(missing_ok=True)

    def relocate(self):
        folder = self.destination()
        if folder:
            return move_models(folder)

    def telegram_pair(self, token):
        import connections

        name = connections.check("telegram", token)
        nonce = secrets.token_urlsafe(16)
        if not webbrowser.open("https://t.me/" + name + "?start=" + nonce):
            raise ValueError("Cannot open Telegram. Check your default browser or enter the chat ID manually.")
        for _ in range(25):
            time.sleep(2)
            _, body = sharing.request(
                "https://api.telegram.org/bot" + token + "/getUpdates",
                b"limit=100",
                {"Content-Type": "application/x-www-form-urlencoded"},
            )
            for entry in json.loads(body).get("result", []):
                message = entry.get("message", {})
                if (
                    message.get("text") == "/start " + nonce
                    and message.get("chat", {}).get("type") == "private"
                ):
                    return str(message["chat"]["id"])
        raise ValueError("No matching /start found. Enter the chat ID manually.")

    def bot_test(self, token, recipient):
        import connections

        connections.check("telegram", token)
        if not re.fullmatch(r"(-?\d+|@[\w]+)", recipient):
            raise ValueError("Invalid destination")
        _, data = sharing.request(
            "https://api.telegram.org/bot" + token + "/sendMessage",
            json.dumps({"chat_id": recipient, "text": "ClipForge · Test ✓"}).encode(),
            {"Content-Type": "application/json"},
        )
        return bool(json.loads(data).get("ok"))
