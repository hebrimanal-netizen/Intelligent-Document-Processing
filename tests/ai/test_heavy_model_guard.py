"""Heavy models stay unloaded when the call is not allowed. Nothing is downloaded."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.document_ai.document_ai_service import analyze_document
from ai_engine.document_ai.donut_engine import run_donut
from ai_engine.document_ai.layoutlm_engine import run_layoutlm
from ai_engine.ocr.paddle_ocr_engine import PaddleOCREngine, PaddleOCRUnavailable
from ai_engine.system_probe import model_load_block

LOW_RAM = {
    "free_bytes": 1690 * 1024 * 1024,
    "total_bytes": 16024 * 1024 * 1024,
    "free_gb": 1.65,
    "total_gb": 15.65,
}
MID_RAM = {
    "free_bytes": 4000 * 1024 * 1024,
    "total_bytes": 16024 * 1024 * 1024,
    "free_gb": 3.91,
    "total_gb": 15.65,
}


def test_ram_gate_uses_the_model_floor(monkeypatch) -> None:
    monkeypatch.setattr("ai_engine.system_probe.ram_snapshot", lambda: LOW_RAM)
    layout = model_load_block("LayoutLM", 3500 * 1024 * 1024)
    assert layout is not None
    assert "1690.0 MB" in layout
    assert "3500 MB" in layout
    monkeypatch.setattr("ai_engine.system_probe.ram_snapshot", lambda: MID_RAM)
    assert model_load_block("LayoutLM", 3500 * 1024 * 1024) is None
    donut = model_load_block("Donut", 5500 * 1024 * 1024)
    assert donut is not None
    assert "5500 MB" in donut


def test_layoutlm_refuses_below_3500_mb(monkeypatch) -> None:
    monkeypatch.setattr(
        "ai_engine.document_ai.layoutlm_engine.model_load_block",
        lambda name, minimum: "Free physical RAM is 1690.0 MB, below 3500 MB, so LayoutLM was not loaded.",
    )
    result = run_layoutlm(r"F:\Intelligent-Document-Processing\models\layoutlm", ["INVOICE"])
    assert result["status"] == "unavailable"
    assert result["executed"] is False
    assert result["text"] == ""
    assert "3500" in result["reason"]
    assert "sequence_length" not in result


def test_ocr_line_boxes_are_scaled_without_loading_layoutlm() -> None:
    from ai_engine.document_ai.layoutlm_engine import normalize_ocr_word_boxes

    page = {
        "width": 200,
        "height": 100,
        "lines": [
            {
                "text": "INVOICE ACME",
                "bbox": [[10, 20], [110, 20], [110, 40], [10, 40]],
            }
        ],
    }
    tokens, boxes = normalize_ocr_word_boxes([page])
    assert tokens == ["INVOICE", "ACME"]
    assert boxes == [[50, 200, 550, 400], [50, 200, 550, 400]]
    missing, no_boxes = normalize_ocr_word_boxes([{"lines": [{"text": "INVOICE"}]}])
    assert missing == ["INVOICE"]
    assert no_boxes is None
    before = set(sys.modules)
    normalize_ocr_word_boxes([page])
    added = set(sys.modules) - before
    assert "torch" not in added
    assert "transformers" not in added


def test_pipeline_passes_ocr_boxes_and_does_not_load_layoutlm(monkeypatch) -> None:
    from ai_engine.document_ai.document_ai_service import analyze_document

    captured: dict = {}

    def stop_before_load(path: str, words: list[str], word_boxes=None) -> dict:
        captured["words"] = words
        captured["boxes"] = word_boxes
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": "stopped before load",
        }

    monkeypatch.setattr(
        "ai_engine.document_ai.document_ai_service.inspect_layoutlm",
        lambda: {
            "status": "ready",
            "executed": False,
            "weights_dir": r"F:\Intelligent-Document-Processing\models\huggingface\microsoft-layoutlm-base-uncased",
            "reason": "weights present",
        },
    )
    monkeypatch.setattr(
        "ai_engine.document_ai.document_ai_service.run_layoutlm",
        stop_before_load,
    )
    page = {
        "width": 200,
        "height": 100,
        "lines": [{"text": "INVOICE ACME", "bbox": [[10, 20], [110, 20], [110, 40], [10, 40]]}],
    }
    before = set(sys.modules)
    report = analyze_document(ocr_pages=[page])
    assert captured["words"] == ["INVOICE", "ACME"]
    assert captured["boxes"] == [[50, 200, 550, 400], [50, 200, 550, 400]]
    assert report["layoutlm"]["executed"] is False
    assert report["status"] == "not_run"
    assert "torch" not in set(sys.modules) - before
    assert "transformers" not in set(sys.modules) - before


def test_layoutlm_does_not_invent_tokens(monkeypatch) -> None:
    monkeypatch.setattr("ai_engine.document_ai.layoutlm_engine.model_load_block", lambda name, minimum: None)
    result = run_layoutlm(r"F:\Intelligent-Document-Processing\models\layoutlm", [])
    assert result["status"] == "not_run"
    assert result["executed"] is False
    assert result["text"] == ""
    assert "no OCR tokens" in result["reason"]


def test_donut_refuses_below_5500_mb(monkeypatch) -> None:
    monkeypatch.setattr(
        "ai_engine.document_ai.donut_engine.model_load_block",
        lambda name, minimum: "Free physical RAM is 1690.0 MB, below 5500 MB, so Donut was not loaded.",
    )
    result = run_donut(r"F:\Intelligent-Document-Processing\models\donut")
    assert result["status"] == "unavailable"
    assert result["executed"] is False
    assert result["text"] == ""
    assert "5500" in result["reason"]
    from ai_engine.document_ai.donut_engine import generate_donut_page

    generated = generate_donut_page(
        r"F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base",
        np.zeros((8, 8, 3), dtype=np.uint8),
    )
    assert generated["executed"] is False
    assert generated["text"] == ""
    assert "5500" in generated["reason"]
    before = set(sys.modules)
    generate_donut_page(
        r"F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base",
        np.zeros((8, 8, 3), dtype=np.uint8),
    )
    added = set(sys.modules) - before
    assert "transformers" not in added
    assert "torch" not in added


def test_paddle_does_not_load_below_3500_mb(monkeypatch) -> None:
    engine = PaddleOCREngine()
    monkeypatch.setattr(engine, "is_available", lambda: (True, "package present"))
    monkeypatch.setattr(
        "ai_engine.ocr.paddle_ocr_engine.model_load_block",
        lambda name, minimum: "Free physical RAM is 1690.0 MB, below 3500 MB, so PaddleOCR was not loaded.",
    )
    image = np.zeros((8, 8, 3), dtype=np.uint8)
    try:
        engine.extract_page(image, 1)
    except PaddleOCRUnavailable as exc:
        assert "3500" in str(exc)
        assert "not loaded" in str(exc).lower()
    else:
        raise AssertionError("PaddleOCR ran below the RAM floor")


def test_ready_layoutlm_is_not_started_when_the_guard_refuses(monkeypatch) -> None:
    monkeypatch.setattr(
        "ai_engine.document_ai.document_ai_service.inspect_layoutlm",
        lambda: {
            "status": "ready",
            "executed": False,
            "weights_dir": r"F:\Intelligent-Document-Processing\models\layoutlm",
            "reason": "weights present",
        },
    )
    monkeypatch.setattr(
        "ai_engine.document_ai.layoutlm_engine.model_load_block",
        lambda name, minimum: "Free physical RAM is 1690.0 MB, below 3500 MB, so LayoutLM was not loaded.",
    )
    report = analyze_document(ocr_pages=[{"lines": [{"text": "INVOICE ACME"}]}])
    assert report["status"] == "not_run"
    assert report["model"] is None
    assert report["layoutlm"]["executed"] is False
    assert "3500" in report["layoutlm"]["reason"]
    assert report["detail"] == "LayoutLM and Donut were not executed."
