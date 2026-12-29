"""Opt-in NVIDIA speech inference. Keep local model folders data-only."""

import hashlib, base64, ctypes
from pathlib import Path
from functools import lru_cache

# Exact CUDA runtime binaries in the compatible Windows PyTorch distribution.
KNOWN = {
    "cudart64_12.dll": "wsmpwiqby6kOJhgllog2eHszEDgEeiZ3DP-3pYPCg0Q",
    "cublasLt64_12.dll": "sZnR_4kqgbf9PVe6F4FUlgm0FQCzYAj-8yYDg5OtRsc",
    "cublas64_12.dll": "lRNUDk7ExR7p5zBBOMLMJVwpqMGB-egMOO-iVzi-zZk",
}
libraries = []


@lru_cache(maxsize=1)
def enable():
    import ctranslate2

    if not ctranslate2.get_cuda_device_count():
        return False
    try:
        libraries.append(ctypes.WinDLL("cublas64_12.dll"))
        return True
    except OSError:
        pass
    folder = Path.home() / "Downloads/Клиппер/python/Lib/site-packages/torch/lib"
    try:
        for lib, digest in KNOWN.items():
            with (folder / lib).open("rb") as f:
                found = (
                    base64.urlsafe_b64encode(hashlib.file_digest(f, "sha256").digest())
                    .decode()
                    .strip("=")
                )
            if found != digest:
                return False
        for lib in KNOWN:
            libraries.append(ctypes.WinDLL(str(folder / lib), winmode=0x800 | 0x200))
        return True
    except OSError:
        return False
