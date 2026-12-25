"""Blank page and a memo that only mentions factures. EasyOCR and, for the memo, Ollama."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.pipeline import EMPTY_OCR_MESSAGE, process_document
from tests.ai.generated_fixtures import create_generated_pdf

UNKNOWN_LINES = (
    "PROJECT-GENERATED FIXTURE",
    "Internal memo",
    "This memo mentions factures, contrats and formulaires only as examples.",
    "It is not a bill.",
)


def _save(name: str, result: dict) -> None:
    path = ROOT / "tests" / "ai" / name
    if path.exists():
        return
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


def test_blank_pdf_is_empty_ocr_not_a_model_failure() -> None:
    import pymupdf

    path = ROOT / "tests" / "ai" / "fixtures" / "blank_document.pdf"
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        document = pymupdf.open()
        try:
            document.new_page(width=595, height=842)
            document.save(path)
        finally:
            document.close()
    result = process_document(str(path))
    _save("real_empty_document.json", result)
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "unknown"
    assert result["extracted_data"] == {}
    assert result["classification"]["source"] == "not_run"
    assert any(EMPTY_OCR_MESSAGE in item for item in result["errors"])
    assert not any("Invalid JSON" in item or "Ollama" in item for item in result["errors"])


def test_a_memo_that_only_mentions_factures_is_not_an_invoice() -> None:
    path = ROOT / "tests" / "ai" / "fixtures" / "mention_only_memo.pdf"
    if not path.is_file():
        path = create_generated_pdf(path, UNKNOWN_LINES)
    result = process_document(str(path))
    _save("real_unknown_mention_memo.json", result)
    assert result["document_type"] != "invoice"
    assert result["document_type"] == "unknown"
    assert result["extracted_data"] == {}
    assert result["classification"]["source"] == "qwen2.5:1.5b"
    assert result["classification"].get("invoice_trained") is False
    routing = result["classification"].get("routing")
    assert routing in {"invoice_guard", "qwen_rules_accepted", "unknown_refusal", "qwen_failed"}
    assert "factures" in result["extracted_text"].lower()
