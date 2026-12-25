"""Writable temporary directory for tests. Never defaults to F:."""

from __future__ import annotations

import os
from pathlib import Path


def writable_test_dir() -> Path:
    candidates: list[Path] = []
    configured = os.getenv("IDP_TEST_TMP") or os.getenv("IDP_TEMP_DIR")
    if configured:
        candidates.append(Path(configured))
    candidates.extend(
        [
            Path(r"D:\IDP-Backup\tmp"),
            Path(r"D:\IDP-tmp"),
            Path(__file__).resolve().parents[2] / "backend" / "storage" / "tmp",
        ]
    )
    for candidate in candidates:
        if candidate.drive.upper() == "F:":
            continue
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            probe = candidate / ".idp_test_write_probe"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return candidate
        except OSError:
            continue
    fallback = Path(os.getenv("TEMP") or os.getenv("TMP") or ".")
    if fallback.drive.upper() == "F:":
        fallback = Path(__file__).resolve().parents[2] / "backend" / "storage" / "tmp"
        fallback.mkdir(parents=True, exist_ok=True)
    return fallback
