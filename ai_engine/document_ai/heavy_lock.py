"""Exclusive lock so LayoutLMv3 and Donut are never loaded together."""

from __future__ import annotations

import os
import time
from pathlib import Path

LOCK_PATH = Path(os.getenv("IDP_TEMP_DIR", r"D:\IDP-Backup\tmp")) / "idp_heavy_model.lock"


def acquire_heavy_lock(owner: str, timeout_s: float = 2.0) -> tuple[bool, str]:
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            fd = os.open(str(LOCK_PATH), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(owner)
            return True, owner
        except FileExistsError:
            time.sleep(0.2)
    current = ""
    try:
        current = LOCK_PATH.read_text(encoding="utf-8")
    except OSError:
        current = "unknown"
    return False, f"Another heavy model is running ({current}). {owner} was not started."


def release_heavy_lock(owner: str) -> None:
    try:
        if LOCK_PATH.is_file() and LOCK_PATH.read_text(encoding="utf-8") == owner:
            LOCK_PATH.unlink()
    except OSError:
        return
