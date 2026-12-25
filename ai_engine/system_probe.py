"""Local machine facts used before any heavy model is started.

Torch is not imported here. CUDA is inferred only from the installed wheel name.
"""

from __future__ import annotations

import ctypes
from importlib.metadata import PackageNotFoundError, distribution, version


LOW_RAM_BYTES = int(1.5 * 1024**3)
# Free physical memory required before a heavy local model is imported.
# PaddleOCR CLI read the ACME invoice fixture on 2026-12-25 with 1910 MB free.
# After that run, 1618 MB remained. The floor is 1400 MiB. EasyOCR stays the default.
# LayoutLM ran 50 FUNSD forwards on 2026-12-23 with 1550.3 MB free; the floor is 1400 MiB.
# Donut stays closed below 5500 MiB.
PADDLE_MIN_FREE_BYTES = 1400 * 1024 * 1024
LAYOUTLM_MIN_FREE_BYTES = 1400 * 1024 * 1024
DONUT_MIN_FREE_BYTES = 5500 * 1024 * 1024


def ram_snapshot() -> dict:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    status = MEMORYSTATUSEX()
    status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return {"free_bytes": None, "total_bytes": None, "free_gb": None, "total_gb": None}
    free = int(status.ullAvailPhys)
    total = int(status.ullTotalPhys)
    return {
        "free_bytes": free,
        "total_bytes": total,
        "free_gb": round(free / (1024**3), 2),
        "total_gb": round(total / (1024**3), 2),
    }


def model_load_block(name: str, minimum_bytes: int) -> str | None:
    """Return a refusal when free physical RAM is below the load floor.

    The check uses available physical memory. It does not import the model.
    """
    free = ram_snapshot().get("free_bytes")
    if not isinstance(free, int):
        return f"Free physical RAM could not be measured, so {name} was not loaded."
    if free < minimum_bytes:
        free_mb = round(free / (1024 * 1024), 1)
        minimum_mb = minimum_bytes // (1024 * 1024)
        return f"Free physical RAM is {free_mb} MB, below {minimum_mb} MB, so {name} was not loaded."
    return None


def torch_distribution() -> str | None:
    """Return the torch build string without importing torch.

    importlib.metadata reports 2.13.0. The local build tag lives in torch/version.py.
    """
    try:
        dist = distribution("torch")
    except PackageNotFoundError:
        return None
    for file in dist.files or []:
        if str(file).replace("\\", "/").endswith("torch/version.py"):
            text = file.locate().read_text(encoding="utf-8", errors="replace")
            for line in text.splitlines():
                if line.startswith("__version__"):
                    return line.split("=", 1)[1].strip().strip("'\"")
    return version("torch")
