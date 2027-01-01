"""Probe the bundled FFmpeg with a real encode. Keep all retries on staged outputs."""
import subprocess
import threading
from functools import lru_cache

NAMES = {"nvenc": "h264_nvenc", "qsv": "h264_qsv", "amf": "h264_amf"}
_lock = threading.Lock()
last = "—"


def arguments(key):
    params = {
        "nvenc": ["-preset", "p4", "-rc", "vbr", "-cq", "20", "-b:v", "0"],
        "qsv": ["-preset", "veryfast", "-global_quality", "20"],
        "amf": ["-quality", "balanced", "-rc", "cqp", "-qp_i", "19", "-qp_p", "21"],
    }
    return ["-c:v", NAMES[key], *params[key]]


@lru_cache(maxsize=6)
def probe(ff, key):
    try:
        job = subprocess.run([str(ff), "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                              "testsrc2=s=640x360:r=30", "-frames:v", "6",
                              *arguments(key), "-pix_fmt", "yuv420p", "-f", "h264", "pipe:1"],
                             capture_output=True, creationflags=0x08000000, timeout=15)
        return job.returncode == 0 and len(job.stdout) > 500
    except (OSError, subprocess.TimeoutExpired):
        return False


def choose(ff, mode):
    if mode == "cpu":
        return None
    with _lock:
        return next((k for k in NAMES if mode in ("auto", k) and probe(ff, k)), None)


def encode(app, opts, args, folder):
    global last
    mode = opts.get("encoder", "cpu")
    device = choose(app.FF, mode)
    if device:
        index = args.index("-c:v")
        assert args[index + 1:index + 5:2] == ["libx264", "veryfast"]
        try:
            app.ff(args[:index] + arguments(device) + args[index + 6:], folder)
            last = NAMES[device]
            return
        except ValueError:
            # ff() overwrites just the temporary target, never the source.
            pass
    app.ff(args, folder)
    last = "CPU (libx264)" if mode == "cpu" else "CPU (fallback)"
