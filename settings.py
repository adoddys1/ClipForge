import json, os, urllib.parse
from pathlib import Path

ROOT = Path(os.environ["LOCALAPPDATA"]) / "ClipForge"
PREF = ROOT / "workspace.json"


def model_root():
    try:
        p = Path(json.loads((ROOT / "location.json").read_text("utf8")))
        if (
            p.is_absolute()
            and p.name == "models"
            and not p.drive.startswith(chr(92))
            and p.is_dir()
        ):
            return p
    except (ValueError, OSError, TypeError):
        pass
    return ROOT / "models"


def atomic(path,text,encoding="utf8"):
    import tempfile
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp=Path(f.name)
    try:
        with temp.open("w",encoding=encoding) as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def read():
    try:
        raw=PREF.read_bytes()
    except OSError:
        return {}
    try:
        data=json.loads(raw)
        if not isinstance(data,dict):
            raise ValueError()
        cleaned=dict(data)
        for k in ("advanced","features","defaults","layout4","profiles","presets","channels","stylePack8","studioPresets"):
            if k in data and not isinstance(data[k],list if k in ("profiles","presets","stylePack8","channels") else dict):
                cleaned.pop(k)
        if cleaned==data:
            return data
    except (ValueError,UnicodeError):
        cleaned={}
    try:
        with PREF.with_suffix(".invalid").open("xb") as backup:
            backup.write(raw)
    except OSError:
        pass
    return cleaned


def save(data):
    clean = {
        k: data[k]
        for k in (
            "locale",
            "lang",
            "search",
            "setup4",
            "advanced",
            "channels",
            "studioPresets",
            "output",
            "layout4",
            "presets",
            "stylePack8",
            "defaults",
            "theme",
            "accent",
            "locked",
            "panes",
            "sizes",
            "widths",
            "manual",
            "selected",
            "speech",
            "features",
        )
        if k in data
    }
    clean["profiles"] = []
    for p in data.get("profiles", [])[:30]:
        url = urllib.parse.urlsplit(p["url"])
        if (
            url.scheme != "https"
            or not url.hostname
            or url.username
            or url.password
            or url.query
            or url.fragment
        ):
            raise ValueError("Use a base HTTPS URL without embedded credentials.")
        clean["profiles"].append(
            {
                k: str(p.get(k, ""))[:256]
                for k in ["name", "type", "url", "model", "audio"]
            }
        )
    ROOT.mkdir(exist_ok=True, parents=True)
    atomic(PREF,json.dumps(clean))
