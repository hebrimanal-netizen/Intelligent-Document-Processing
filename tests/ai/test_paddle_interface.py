"""PaddleOCR is optional. These tests must not import paddle or invent OCR text."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import settings
from ai_engine.ocr.easyocr_engine import EasyOCREngine
from ai_engine.ocr.ocr_result import OCRResult
from ai_engine.ocr.ocr_service import build_engine, extract_text
from ai_engine.ocr.paddle_ocr_engine import PaddleOCREngine, parse_paddle_output
from ai_engine.preprocessing.preprocessing_service import PreparedDocument, PreparedPage

PROOF = ROOT / "tests" / "ai" / "paddle_invoice_2026-12-10.json"
PADDLE_PYTHON = Path(r"F:\idp-envs\paddle\Scripts\python.exe")


def _paddle_was_not_imported() -> None:
    assert "paddle" not in sys.modules
    assert "paddleocr" not in sys.modules


def _blank_document() -> PreparedDocument:
    image = np.zeros((8, 8, 3), dtype=np.uint8)
    page = PreparedPage(page_number=1, image_rgb=image, width=8, height=8, skew_angle=0.0)
    return PreparedDocument(source_path="memory.png", suffix=".png", pages=[page])


def test_paddleocr_availability_does_not_import_paddle() -> None:
    engine = PaddleOCREngine()
    available, detail = engine.is_available()
    if PADDLE_PYTHON.is_file():
        assert available is True
        assert "paddle" in detail.lower() or "f:\\idp-envs\\paddle" in detail.lower() or "interpreter" in detail.lower()
    else:
        assert available is False
        assert "no text was generated" in detail.lower() or "not installed" in detail.lower()
    _paddle_was_not_imported()


def test_default_engine_is_easyocr_without_loading_a_reader() -> None:
    assert settings.ocr_engine == "easyocr"
    engine = build_engine()
    assert isinstance(engine, EasyOCREngine)
    assert engine.name == "easyocr"
    assert engine._reader is None
    _paddle_was_not_imported()


def test_process_document_keeps_easyocr_unless_an_engine_is_named(monkeypatch) -> None:
    from ai_engine.ocr.ocr_result import OCRResult
    from ai_engine.pipeline import process_document

    seen: dict[str, str | None] = {}

    def fake_prepare(path: str) -> PreparedDocument:
        return _blank_document()

    def fake_extract(prepared: PreparedDocument, engine_name: str | None = None) -> OCRResult:
        seen["engine"] = engine_name
        return OCRResult(engine=engine_name or "easyocr")

    monkeypatch.setattr("ai_engine.pipeline.prepare_document", fake_prepare)
    monkeypatch.setattr("ai_engine.pipeline.extract_text", fake_extract)
    omitted = process_document("memory.png", document_type="invoice")
    assert seen["engine"] == "easyocr"
    assert omitted["processing_status"] == "failed"
    assert omitted["ocr"]["full_text"] == ""
    assert settings.ocr_engine == "easyocr"
    before = set(sys.modules)
    named = process_document("memory.png", document_type="invoice", ocr_engine="tesseract")
    assert seen["engine"] == "tesseract"
    assert named["ocr"]["engine"] == "tesseract"
    assert named["ocr"]["full_text"] == ""
    added = set(sys.modules) - before
    assert "easyocr" not in added
    assert "pytesseract" not in added
    _paddle_was_not_imported()


def test_explicit_tesseract_selection_does_not_import_pytesseract() -> None:
    from ai_engine.ocr.tesseract_engine import TesseractEngine

    before = set(sys.modules)
    engine = build_engine("tesseract")
    assert isinstance(engine, TesseractEngine)
    assert engine.name == "tesseract"
    assert settings.ocr_engine == "easyocr"
    added = set(sys.modules) - before
    assert "pytesseract" not in added
    _paddle_was_not_imported()


def test_explicit_paddle_selection_does_not_import_the_package() -> None:
    before = set(sys.modules)
    engine = build_engine("paddleocr")
    assert isinstance(engine, PaddleOCREngine)
    assert engine.name == "paddleocr"
    added = set(sys.modules) - before
    assert not any(name == "paddle" or name.startswith("paddle.") or name.startswith("paddleocr") for name in added)
    _paddle_was_not_imported()


def test_paddle_without_usable_text_falls_back_to_easyocr(monkeypatch) -> None:
    from ai_engine.ocr import ocr_service

    calls: list[str] = []

    def fake_run(prepared: PreparedDocument, engine_name: str) -> OCRResult:
        calls.append(engine_name)
        if engine_name == "paddleocr":
            result = OCRResult(engine="paddleocr")
            result.errors.append("PaddleOCR produced no usable text. No text was generated.")
            return result
        result = OCRResult(engine="easyocr")
        result.errors.append("OCR returned no readable text.")
        return result

    monkeypatch.setattr(ocr_service, "_run_engine", fake_run)
    result = extract_text(_blank_document(), "paddleocr")
    assert calls == ["paddleocr", "easyocr"]
    assert result.engine == "easyocr"
    assert any("EasyOCR fallback was used" in item for item in result.errors)
    _paddle_was_not_imported()


def test_mocked_paddle_lines_keep_the_easyocr_output_keys() -> None:
    raw = [[
        [[[1.0, 2.0], [9.0, 2.0], [9.0, 8.0], [1.0, 8.0]], ("INVOICE", 0.91)],
        [[[1.0, 10.0], [20.0, 10.0], [20.0, 16.0], [1.0, 16.0]], ("ACME SA", 0.8)],
    ]]
    page = parse_paddle_output(raw, page_number=1, width=30, height=40)
    payload = OCRResult(engine="paddleocr", pages=[page]).to_dict()
    assert set(payload) == {"engine", "page_count", "full_text", "pages", "errors"}
    assert payload["engine"] == "paddleocr"
    assert payload["full_text"] == "INVOICE\nACME SA"
    page_payload = payload["pages"][0]
    assert page_payload["text"] == "INVOICE\nACME SA"
    assert page_payload["mean_confidence"] == 0.855
    line = page_payload["lines"][0]
    assert line["text"] == "INVOICE"
    assert line["confidence"] == 0.91
    assert line["bbox"][0] == [1.0, 2.0]
    _paddle_was_not_imported()


def test_saved_paddle_proof_keeps_the_recorded_shape() -> None:
    payload = json.loads(PROOF.read_text(encoding="utf-8"))
    assert payload["executed"] is True
    assert payload["engine"] == "paddleocr"
    assert payload["comparison"]["exact_match"] is True
    assert payload["default_engine_unchanged"] == "easyocr"
    assert payload["line_count"] == 8
    assert payload["full_text"].splitlines() == [
        "INVOICE",
        "Supplier: ACME SA",
        "Invoice number: FAC-001",
        "Invoice date: 2026-12-05",
        "Total before tax: 10000",
        "Tax amount: 2000",
        "Total including tax: 12000",
        "Currency: EUR",
    ]
    for line in payload["lines"]:
        assert line["text"]
        assert isinstance(line["confidence"], float)
        assert line["bbox"]
    _paddle_was_not_imported()


def test_pipeline_import_does_not_load_paddle_or_the_separate_venv() -> None:
    before = set(sys.modules)
    import ai_engine.pipeline as pipeline

    _paddle_was_not_imported()
    added = set(sys.modules) - before
    assert "easyocr" not in added
    assert "paddle" not in added
    assert "paddleocr" not in added
    source = Path(pipeline.__file__).read_text(encoding="utf-8")
    assert "idp-envs" not in source
    assert "extract_text(prepared, engine_name=selected_engine)" in source
    assert settings.ocr_engine == "easyocr"
