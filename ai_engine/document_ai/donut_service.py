"""Donut alternative engine. EasyOCR remains the production OCR text."""

from __future__ import annotations

import uuid
from pathlib import Path

from ai_engine.document_ai.donut_engine import generate_donut_page, inspect_donut
from ai_engine.document_ai.heavy_lock import acquire_heavy_lock, release_heavy_lock
from ai_engine.system_probe import DONUT_MIN_FREE_BYTES, model_load_block, ram_snapshot


def donut_status() -> dict:
    report = inspect_donut()
    report["integrated_as_alternative_engine"] = False
    report["replaces_easyocr"] = False
    report["ram"] = ram_snapshot()
    report["min_free_bytes"] = DONUT_MIN_FREE_BYTES
    return report


def _page_rgb(file_path: Path):
    import numpy as np
    from PIL import Image

    suffix = file_path.suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg"}:
        image = Image.open(file_path).convert("RGB")
        array = np.asarray(image)
        image.close()
        return array
    import fitz

    doc = fitz.open(file_path)
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    array = np.asarray(image)
    doc.close()
    return array


def run_donut_on_file(file_path: str) -> dict:
    blocked = model_load_block("Donut", DONUT_MIN_FREE_BYTES)
    if blocked:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": blocked,
            "replaces_easyocr": False,
        }
    acquired, lock_detail = acquire_heavy_lock("donut")
    if not acquired:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": lock_detail,
            "replaces_easyocr": False,
        }
    try:
        inspect = inspect_donut()
        weights = inspect.get("weights_dir")
        if not weights:
            return {
                "status": "unavailable",
                "executed": False,
                "text": "",
                "reason": inspect.get("reason") or "Donut weights missing.",
                "replaces_easyocr": False,
            }
        result = generate_donut_page(str(weights), _page_rgb(Path(file_path)))
        result["replaces_easyocr"] = False
        result["job_token"] = uuid.uuid4().hex
        return result
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": str(exc),
            "replaces_easyocr": False,
        }
    finally:
        release_heavy_lock("donut")
