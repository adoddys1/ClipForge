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


def read():
    try:
        return json.loads(PREF.read_text("utf8"))
    except (ValueError, OSError):
        return {}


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
    PREF.with_suffix(".tmp").write_text(json.dumps(clean), "utf8")
    PREF.with_suffix(".tmp").replace(PREF)
