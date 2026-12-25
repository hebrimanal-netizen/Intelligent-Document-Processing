"""Select the OCR engine and read every prepared page."""

from __future__ import annotations

import logging

from ai_engine.config import settings
from ai_engine.ocr.easyocr_engine import EasyOCREngine
from ai_engine.ocr.ocr_result import OCRResult
from ai_engine.ocr.paddle_ocr_engine import PaddleOCREngine
from ai_engine.ocr.tesseract_engine import TesseractEngine
from ai_engine.preprocessing.preprocessing_service import PreparedDocument

logger = logging.getLogger(__name__)


def build_engine(name: str | None = None) -> EasyOCREngine | PaddleOCREngine | TesseractEngine:
    selected = (name or settings.ocr_engine).strip().lower()
    if selected == "easyocr":
        return EasyOCREngine()
    if selected == "paddleocr":
        return PaddleOCREngine()
    if selected == "tesseract":
        return TesseractEngine()
    raise ValueError(f"Unknown OCR engine {selected!r}. Use 'easyocr', 'paddleocr', or 'tesseract'.")


def _run_engine(prepared: PreparedDocument, engine_name: str) -> OCRResult:
    engine = build_engine(engine_name)
    result = OCRResult(engine=engine.name)
    try:
        available, detail = engine.is_available()
        if not available:
            result.errors.append(detail)
            return result
        for page in prepared.pages:
            try:
                result.pages.append(engine.extract_page(page.image_rgb, page.page_number))
            except Exception as exc:
                logger.exception("OCR failed on page %s", page.page_number)
                result.errors.append(f"Page {page.page_number}: {exc}")
        if not result.full_text.strip() and not result.errors:
            result.errors.append("OCR returned no readable text.")
        return result
    finally:
        engine.close()


def extract_text(prepared: PreparedDocument, engine_name: str | None = None) -> OCRResult:
    selected = (engine_name or settings.ocr_engine or "easyocr").strip().lower()
    result = _run_engine(prepared, selected)
    if selected != "easyocr" and not result.full_text.strip():
        fallback = _run_engine(prepared, "easyocr")
        fallback.errors = [
            f"{selected} produced no usable text. EasyOCR fallback was used.",
            *result.errors,
            *fallback.errors,
        ]
        return fallback
    return result
