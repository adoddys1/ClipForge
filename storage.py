"""Project media portability and draft recovery."""
from pathlib import Path
import json,shutil,tempfile,os
import settings

def persist(src, target, cache, bundle=False):
    if not bundle and not src.is_relative_to(cache):
        return str(src)
    folder=target.parent/(target.name+".media")
    folder.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder,suffix=src.suffix,delete=False) as f:
        dst=Path(f.name)
    try:
        shutil.copyfile(src,dst)
    except Exception:
        dst.unlink(missing_ok=True)
        raise
    return str(dst.relative_to(target.parent))


def locate(value,project,window,dialog,allowed):
    p=Path(value)
    if not value or p.suffix.lower() not in allowed or p.drive.startswith(chr(92)):
        raise ValueError("Invalid media")
    if not p.is_absolute():
        p=(project.parent/p).resolve()
        if not p.is_relative_to(project.parent.resolve()):
            raise ValueError("Invalid relative media")
    if p.is_file():
        return p
    if not window.create_confirmation_dialog("ClipForge",f"{p.name} — файл не найден. Указать файл? / Locate missing media?"):
        raise ValueError("Missing: "+p.name)
    result=window.create_file_dialog(dialog)
    if not result or Path(result[0]).suffix.lower() not in allowed or not Path(result[0]).is_file():
        raise ValueError("Missing: "+p.name)
    return Path(result[0])


def draft(path):
    data=json.loads(path.read_text("utf8"))
    if not isinstance(data,dict) or not isinstance(data.get("files"),dict) or not all(isinstance(s,str) for s in data["files"].values()):
        raise ValueError("Invalid draft")
    return data


def restore(path):
    for file in (path,path.with_suffix(".bak")):
        try:
            return draft(file)
        except (ValueError,OSError):
            pass
    return None

