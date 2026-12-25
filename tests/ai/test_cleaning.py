"""Invoice cleaning against a known OCR string. The LLM is not called."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.cleaning.validation_service import clean_invoice
from ai_engine.llm.json_parser import parse_json_object


OCR_TEXT = "\n".join(
    [
        "Supplier: ACME SA",
        "Invoice number: FAC-001",
        "Invoice date: 2026-12-05",
        "Total before tax: 10000",
        "Tax amount: 2000",
        "Total including tax: 12000",
        "Currency: EUR",
    ]
)


def test_unsupported_values_become_null() -> None:
    raw = {
        "supplier": "ACME SA",
        "invoice_number": "FAC-001",
        "invoice_date": "2026-12-05",
        "due_date": "2026-01-01",
        "total_before_tax": 10000,
        "tax_amount": 9999,
        "total_including_tax": 12000,
        "currency": "EUR",
    }
    cleaned, errors = clean_invoice(raw, OCR_TEXT)
    assert cleaned["supplier"] == "ACME SA"
    assert cleaned["invoice_number"] == "FAC-001"
    assert cleaned["invoice_date"] == "2026-12-05"
    assert cleaned["due_date"] is None
    assert cleaned["total_before_tax"] == 10000
    assert cleaned["tax_amount"] is None
    assert cleaned["total_including_tax"] == 12000
    assert cleaned["currency"] == "EUR"
    assert any("due_date" in error for error in errors)
    assert any("tax_amount" in error for error in errors)


def test_substring_of_a_longer_token_is_not_grounded() -> None:
    cleaned, errors = clean_invoice(
        {
            "supplier": "ACME",
            "invoice_number": "FAC",
            "invoice_date": "2026-12-05",
            "due_date": None,
            "total_before_tax": 10000,
            "tax_amount": 2000,
            "total_including_tax": 12000,
            "currency": "EU",
        },
        OCR_TEXT,
    )
    assert cleaned["supplier"] == "ACME"
    assert cleaned["invoice_number"] == "FAC"
    assert cleaned["currency"] is None
    assert any("currency" in error for error in errors)


def test_json_parser_reads_an_object_and_rejects_other_shapes() -> None:
    parsed, error = parse_json_object('```json\n{"supplier": "ACME SA", "due_date": null}\n```')
    assert error is None
    assert parsed == {"supplier": "ACME SA", "due_date": None}
    parsed, error = parse_json_object("[1, 2]")
    assert parsed is None
    assert error is not None
