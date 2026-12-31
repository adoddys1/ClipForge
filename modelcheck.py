from functools import lru_cache
import hashlib,json
from weights_manifest import WEIGHTS


@lru_cache(maxsize=256)
def _check(path,size,stamp,name,filename,verify):
    expected,digest=WEIGHTS[name,filename]
    if size!=expected:return False
    if verify:
        with path.open('rb') as f:
            return hashlib.file_digest(f,'sha256').hexdigest()==digest
    if filename.endswith(".json"):
        return isinstance(json.loads(path.read_bytes()),dict)
    return True


def valid(path,name,filename=None,verify=False):
    try:
        stat=path.stat()
        return path.is_file() and _check(path,stat.st_size,stat.st_mtime_ns,name,filename or path.name,verify)
    except (ValueError,OSError,KeyError):
        return False


def external(path):
    try:
        return _external(path,path.stat().st_mtime_ns,path.stat().st_size)
    except OSError:
        return False

@lru_cache(maxsize=256)
def _external(path,stamp,size):
    try:
        if not path.is_file():return False
        if path.suffix==".json":
            return isinstance(json.loads(path.read_bytes()),dict)
        return path.stat().st_size>=200000
    except (ValueError,OSError):
        return False

