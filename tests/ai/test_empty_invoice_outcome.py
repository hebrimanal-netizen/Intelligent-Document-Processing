"""Unit test for the all-null invoice outcome. The LLM is not called."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.extraction.schemas import empty_contract, empty_invoice
from ai_engine.pipeline import (
    EMPTY_EXTRACTION_MESSAGE,
    EMPTY_OCR_MESSAGE,
    LLM_FAILURE_MESSAGE,
    LLM_INVOICE_FAILURE_MESSAGE,
    UNGROUNDED_INVOICE_MESSAGE,
    apply_empty_invoice_outcome,
)


def test_all_null_invoice_is_an_empty_extraction_not_a_relabel() -> None:
    document_type, data, note = apply_empty_invoice_outcome("invoice", empty_invoice(), "CAHIER DES CHARGES")
    assert document_type == "invoice"
    assert data["supplier"] is None
    assert note == UNGROUNDED_INVOICE_MESSAGE
    assert "no usable text" not in (note or "")


def test_invoice_word_keeps_null_fields_and_is_not_a_silent_success() -> None:
    document_type, data, note = apply_empty_invoice_outcome("invoice", empty_invoice(), "INVOICE\nSupplier missing")
    assert document_type == "invoice"
    assert data["supplier"] is None
    assert note == UNGROUNDED_INVOICE_MESSAGE
    assert "no usable text" not in note


def test_grounded_invoice_values_are_kept_when_the_word_is_present() -> None:
    fields = empty_invoice()
    fields["supplier"] = "ACME SA"
    document_type, data, note = apply_empty_invoice_outcome("invoice", fields, "INVOICE\nSupplier: ACME SA")
    assert document_type == "invoice"
    assert data["supplier"] == "ACME SA"
    assert note is None


def test_grounded_values_are_not_cleared_by_a_single_missing_word() -> None:
    fields = empty_invoice()
    fields["supplier"] = "Intelligent Document Processing"
    document_type, data, note = apply_empty_invoice_outcome(
        "invoice",
        fields,
        "CAHIER DES CHARGES\nIntelligent Document Processing",
    )
    assert document_type == "invoice"
    assert data["supplier"] == "Intelligent Document Processing"
    assert note is None


def test_invalid_json_is_not_reported_as_empty_ocr() -> None:
    document_type, data, note = apply_empty_invoice_outcome(
        "invoice",
        empty_invoice(),
        "INVOICE\nTotal missing",
        ["Invalid JSON: Expecting value"],
    )
    assert document_type == "invoice"
    assert all(value is None for value in data.values())
    assert note == LLM_INVOICE_FAILURE_MESSAGE
    assert note != EMPTY_OCR_MESSAGE
    assert "no usable text" not in (note or "")


def test_empty_ocr_message_is_distinct_from_an_llm_failure() -> None:
    assert "no usable text" in EMPTY_OCR_MESSAGE
    assert "not a local-model failure" in EMPTY_OCR_MESSAGE
    assert "Invalid JSON" not in EMPTY_OCR_MESSAGE
    assert "local model" in LLM_INVOICE_FAILURE_MESSAGE
    assert "no usable text" not in LLM_INVOICE_FAILURE_MESSAGE


def test_other_types_with_a_kept_value_are_unchanged() -> None:
    document_type, data, note = apply_empty_invoice_outcome(
        "contract",
        {"contract_title": "Service Agreement"},
        "notes",
    )
    assert document_type == "contract"
    assert note is None
    assert data["contract_title"] == "Service Agreement"


def test_all_null_contract_is_an_empty_extraction() -> None:
    document_type, data, note = apply_empty_invoice_outcome("contract", empty_contract(), "CONTRACT")
    assert document_type == "contract"
    assert data["contract_title"] is None
    assert note == EMPTY_EXTRACTION_MESSAGE
    assert "local-model failure" in note


def test_invalid_contract_json_is_a_model_failure() -> None:
    document_type, data, note = apply_empty_invoice_outcome(
        "contract",
        empty_contract(),
        "CONTRACT",
        ["Invalid JSON: Expecting value"],
    )
    assert document_type == "contract"
    assert all(value is None for value in data.values())
    assert note == LLM_FAILURE_MESSAGE
    assert "empty extraction" in note
    assert note != EMPTY_OCR_MESSAGE
