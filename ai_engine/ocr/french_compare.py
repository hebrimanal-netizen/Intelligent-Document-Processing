"""Compare English and Latin EasyOCR on one PDF. Latin weights are not downloaded here."""

from __future__ import annotations

import gc
import hashlib
from pathlib import Path

from ai_engine.config import settings
from ai_engine.ocr.easyocr_engine import EasyOCREngine
from ai_engine.preprocessing.preprocessing_service import prepare_document

LATIN_MD5 = "469869130aad1a34e8f9086f4262bc59"
LATIN_URL = "https://github.com/JaidedAI/EasyOCR/releases/download/v1.3/latin_g2.zip"
LATIN_BYTES = 14284936


def latin_weight_status() -> dict:
    path = settings.easyocr_model_dir / "latin_g2.pth"
    if not path.is_file():
        return {
            "present": False,
            "path": str(path),
            "url": LATIN_URL,
            "content_length": LATIN_BYTES,
            "reason": "latin_g2.pth is not in the EasyOCR model directory.",
        }
    digest = hashlib.md5(path.read_bytes()).hexdigest()
    return {
        "present": digest == LATIN_MD5,
        "path": str(path),
        "bytes": path.stat().st_size,
        "md5": digest,
        "expected_md5": LATIN_MD5,
        "url": LATIN_URL,
        "content_length": LATIN_BYTES,
    }


def compare_pdf_languages(file_path: str) -> dict:
    status = latin_weight_status()
    if not status.get("present"):
        raise FileNotFoundError(status.get("reason") or "Latin EasyOCR weights are not available.")
    prepared = prepare_document(file_path)
    try:
        english = _read(prepared, ("en",))
        gc.collect()
        french = _read(prepared, ("fr",))
    finally:
        del prepared
        gc.collect()
    return {
        "source": str(Path(file_path).name),
        "page_count": len(english["pages"]),
        "english": english,
        "french_latin": french,
        "latin_weight": status,
        "note": "french_latin uses EasyOCR language fr, which loads latin_g2.pth. This is not a full-document score.",
    }


def _read(prepared, languages: tuple[str, ...]) -> dict:
    engine = EasyOCREngine(languages=languages, download_enabled=False)
    pages = []
    try:
        for page in prepared.pages:
            result = engine.extract_page(page.image_rgb, page.page_number)
            pages.append({"page_number": page.page_number, "text": result.text, "line_count": len(result.lines)})
    finally:
        engine.close()
        gc.collect()
    return {"languages": list(languages), "pages": pages, "text": "\n\n".join(page["text"] for page in pages if page["text"])}
