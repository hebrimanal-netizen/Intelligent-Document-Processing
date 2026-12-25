"""Pipeline refusals that do not load OCR or a local LLM."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from ai_engine.extraction.schemas import FIELDS_BY_TYPE
from ai_engine.pipeline import process_document
from writable_tmp import writable_test_dir

AI_DIR = ROOT / "tests" / "ai"


def test_damaged_pdf_fails_without_invented_text() -> None:
    damaged = writable_test_dir() / "idp_damaged_2026-12-20.pdf"
    damaged.write_bytes(b"%PDF-1.4\nthis is not a readable pdf body")
    result = process_document(str(damaged), document_type="invoice")
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "invoice"
    assert result["extracted_text"] == ""
    assert all(value is None for value in result["extracted_data"].values())
    assert result["ocr"]["engine"] is None
    assert result["errors"]


def test_stored_four_category_proofs_keep_schema_and_nulls() -> None:
    proofs = (
        ("real_invoice_after_classifier.json", "invoice"),
        ("real_generated_contract_after_classifier.json", "contract"),
        ("real_generated_form_after_classifier.json", "form"),
        ("real_generated_administrative_after_classifier.json", "administrative"),
    )
    for name, expected in proofs:
        payload = json.loads((AI_DIR / name).read_text(encoding="utf-8"))
        assert payload["document_type"] == expected
        assert set(payload["extracted_data"]) == set(FIELDS_BY_TYPE[expected])
        if expected == "invoice":
            assert payload["extracted_data"]["due_date"] is None
        if expected == "form":
            assert payload["extracted_data"]["important_information"] is None


def test_unknown_stored_proofs_extract_no_schema() -> None:
    for name in ("real_empty_document.json", "real_unknown_mention_memo.json"):
        payload = json.loads((AI_DIR / name).read_text(encoding="utf-8"))
        assert payload["document_type"] == "unknown"
        assert payload["extracted_data"] == {}
