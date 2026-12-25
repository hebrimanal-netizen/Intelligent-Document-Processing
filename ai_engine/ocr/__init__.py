"""OCR engines. EasyOCR is the default. PaddleOCR is optional and is not imported at load time."""

from ai_engine.ocr.ocr_service import extract_text

__all__ = ["extract_text"]
