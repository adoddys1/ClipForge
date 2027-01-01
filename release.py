"""Shared release identity and GitHub update selection."""
import re, json, hashlib, shutil, urllib.request, os, subprocess, sys
from pathlib import Path
import settings

VERSION = "1.0.1"
BETA = False
REPO = "adoddys1/ClipForge"
BASE = f"https://github.com/{REPO}/releases/download/"
TAG = f"v{VERSION}" + ("-beta" if BETA else "")
EXE = "ClipForge-" + ("0.7" if VERSION == "0.7.0" and BETA else VERSION) + ".exe"


def candidates(rows, beta):
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get("tag_name"),str):
            continue
        tag = row["tag_name"]
        m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)(-beta)?", tag)
        if not m or row.get("draft"):
            continue
        preview = bool(m[4] or row.get("prerelease"))
        key = (*map(int,m.groups()[:3]),not preview)
        if (preview and not beta) or key <= (*map(int,VERSION.split(".")),not BETA):
            continue
        name = f"ClipForge-{'.'.join(m.groups()[:3])}.exe"
        assets = row.get("assets")
        if not isinstance(assets,list):
            continue
        for a in assets:
            if not isinstance(a,dict) or not isinstance(a.get("digest"),str):
                continue
            url = BASE + tag + "/" + name
            digest = a.get("digest") or ""
            if a.get("name") == name and a.get("browser_download_url") == url and re.fullmatch("sha256:[0-9a-f]{64}",digest):
                yield key,tag,name,url,digest


def newest():
    beta = settings.read().get("advanced",{}).get("beta",BETA)
    with urllib.request.urlopen(f"https://api.github.com/repos/{REPO}/releases?per_page=100",timeout=12) as res:
        return max(candidates(json.load(res),beta),default=None)


def checksum(path):
    with path.open("rb") as f:
        return "sha256:"+hashlib.file_digest(f,"sha256").hexdigest()


def check(download=False):
    row = newest()
    if not row:
        return VERSION
    _,tag,name,url,digest = row
    if not download:
        return tag
    folder = settings.ROOT/"updates"
    folder.mkdir(exist_ok=True,parents=True)
    dest = folder/name
    if not dest.is_file() or checksum(dest)!=digest:
        import tempfile
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            part = Path(temp)/name
            with urllib.request.urlopen(url,timeout=90) as r,part.open("wb") as f:
                shutil.copyfileobj(r,f)
            if checksum(part)!=digest:
                raise ValueError("Update checksum mismatch")
            part.replace(dest)
    settings.atomic(folder/"ready.json",json.dumps(dict(name=name,tag=tag)))
    return str(dest)


def install():
    pending = settings.ROOT/"updates"/"ready.json"
    if not getattr(sys,"frozen",False) or not pending.is_file():
        return False
    record = json.loads(pending.read_text("utf8"))
    row = newest()
    if not row or record != dict(name=row[2],tag=row[1]):
        return False
    path = pending.parent/row[2]
    if path.is_symlink() or checksum(path)!=row[4]:
        raise ValueError("Update checksum mismatch")
    subprocess.Popen([str(path),"--install-update"],env={**os.environ,"PYINSTALLER_RESET_ENVIRONMENT":"1"})
    return True

