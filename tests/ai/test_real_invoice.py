"""Run the pipeline on a real PDF. EasyOCR and Ollama are called. Nothing is mocked."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.cleaning.data_cleaner import compact_alnum, numbers_in_text
from ai_engine.extraction.schemas import INVOICE_FIELDS
from ai_engine.pipeline import process_document
from tests.ai.assert_document_ai import assert_document_ai_honest
from tests.ai.sample_invoice import create_sample_invoice


def test_real_invoice_pipeline(tmp_path: Path) -> None:
    pdf_path = create_sample_invoice(ROOT / "tests" / "ai" / "fixtures" / "sample_invoice.pdf")
    result = process_document(str(pdf_path))
    report_path = ROOT / "tests" / "ai" / "real_invoice_after_classifier.json"
    if not report_path.exists():
        report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    assert result["document_type"] == "invoice"
    data = result["extracted_data"]
    assert data["supplier"] == "ACME SA"
    assert data["invoice_number"] == "FAC-001"
    assert data["invoice_date"] == "2026-12-05"
    assert data["due_date"] is None
    assert data["total_before_tax"] == 10000
    assert data["tax_amount"] == 2000
    assert data["total_including_tax"] == 12000
    assert data["currency"] == "EUR"
    assert "ACME SA" in result["field_evidence"]["supplier"]
    assert_document_ai_honest(result["document_analysis"])
    assert result["ocr"]["engine"] == "easyocr"
    assert result["processing_status"] in {"partial", "processed"}
    assert result["extracted_text"].strip()
    assert set(result["extracted_data"]) == set(INVOICE_FIELDS)
    _assert_values_are_in_ocr_text(result["extracted_data"], result["extracted_text"])
    assert result["raw_llm_output"]


def _assert_values_are_in_ocr_text(data: dict, ocr_text: str) -> None:
    recognized_numbers = numbers_in_text(ocr_text)
    for field, value in data.items():
        if value is None:
            continue
        if isinstance(value, (int, float)):
            assert any(abs(candidate - float(value)) < 0.001 for candidate in recognized_numbers), field
        else:
            assert compact_alnum(str(value)) in compact_alnum(ocr_text), field
