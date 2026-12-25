"""OCR noise gates. Noisy contract/administrative values stay null. Nothing is invented."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.cleaning.ocr_quality import assess_ocr_quality, value_looks_noisy
from ai_engine.cleaning.validation_service import (
    clean_administrative,
    clean_contract,
    clean_form,
    clean_invoice,
)


CLEAN_CONTRACT = "\n".join(
    [
        "Contract title: Service Agreement",
        "Parties: ACME SA",
        "Parties: Northwind Ltd",
        "Contract reference: CTR-2026-14",
        "Start date: 2026-01-01",
        "End date: 2026-12-31",
        "Either party may end the agreement with thirty days notice.",
    ]
)

NOISY_CONTRACT = "\n".join(
    [
        "C0ntr4ct t1tle: S3rv1ce @@@ ###",
        "P4rt1es: ACME ||| SA",
        "||| \\\\ ~~~ ____",
        "x x x x x x x x x x",
        "a b c d e f g h i j k",
        "@@@ ### $$$ %%% ^^^",
    ]
)

CLEAN_ADMIN = (
    "Document category: Residence Certificate\nReference: ADM-7781\n"
    "Date: 2026-03-15\nIssuing organization: City Hall\n"
    "This certificate confirms the registered address."
)

NOISY_ADMIN = "\n".join(
    [
        "F3d3r4l R3g1st3r / V0l 91",
        "||| \\\\ ~~~ ____ @@@",
        "x x x x x x x x",
        "a b c d e f g h i",
        "### $$$ %%% ^^^ &&&",
    ]
)


def test_clean_contract_ocr_is_usable() -> None:
    report = assess_ocr_quality(CLEAN_CONTRACT)
    assert report["too_noisy"] is False
    assert report["usable"] is True


def test_noisy_ocr_is_flagged() -> None:
    report = assess_ocr_quality(NOISY_CONTRACT)
    assert report["too_noisy"] is True
    assert report["usable"] is False
    assert value_looks_noisy("S3rv1ce @@@ ###") is True


def test_noisy_contract_does_not_keep_unreliable_prose() -> None:
    cleaned, errors = clean_contract(
        {
            "contract_title": "S3rv1ce @@@ ###",
            "parties": ["ACME ||| SA"],
            "contract_reference": "|||",
            "start_date": None,
            "end_date": None,
            "important_information": "||| \\\\ ~~~ ____",
        },
        NOISY_CONTRACT,
    )
    assert cleaned["contract_title"] is None
    assert cleaned["important_information"] is None
    assert cleaned["contract_reference"] is None
    assert any("noisy" in error.lower() or "too noisy" in error.lower() for error in errors)


def test_clean_contract_still_keeps_grounded_fields() -> None:
    cleaned, _errors = clean_contract(
        {
            "contract_title": "Service Agreement",
            "parties": ["ACME SA", "Northwind Ltd"],
            "contract_reference": "CTR-2026-14",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "important_information": "Either party may end the agreement with thirty days notice.",
        },
        CLEAN_CONTRACT,
    )
    assert cleaned["contract_title"] == "Service Agreement"
    assert cleaned["parties"] == ["ACME SA", "Northwind Ltd"]
    assert cleaned["important_information"] == "Either party may end the agreement with thirty days notice."


def test_noisy_administrative_nulls_unreliable_fields() -> None:
    cleaned, errors = clean_administrative(
        {
            "document_category": "F3d3r4l R3g1st3r",
            "reference": "|||",
            "date": None,
            "issuing_organization": "@@@ ###",
            "important_information": "x x x x x x x x",
        },
        NOISY_ADMIN,
    )
    assert cleaned["document_category"] is None
    assert cleaned["reference"] is None
    assert cleaned["issuing_organization"] is None
    assert cleaned["important_information"] is None
    assert any("noisy" in error.lower() or "too noisy" in error.lower() for error in errors)


def test_clean_administrative_keeps_grounded_fields() -> None:
    cleaned, _errors = clean_administrative(
        {
            "document_category": "Residence Certificate",
            "reference": "ADM-7781",
            "date": "2026-03-15",
            "issuing_organization": "City Hall",
            "important_information": "This certificate confirms the registered address.",
        },
        CLEAN_ADMIN,
    )
    assert cleaned["reference"] == "ADM-7781"
    assert cleaned["issuing_organization"] == "City Hall"


CLEAN_FORM = "\n".join(
    [
        "Form type: Leave Request",
        "Field name: Employee name",
        "Field value: Ada Lovelace",
        "Field name: Department",
        "Field value: Research",
        "Submit this form before the leave starts.",
    ]
)

NOISY_FORM = "\n".join(
    [
        "F0rm typ3: L34v3 @@@",
        "||| \\\\ ~~~ ____",
        "x x x x x x x x",
        "a b c d e f g h i",
        "### $$$ %%% ^^^",
    ]
)


def test_noisy_form_nulls_unreliable_fields() -> None:
    cleaned, errors = clean_form(
        {
            "form_type": "L34v3 @@@",
            "field_names": ["|||"],
            "field_values": ["x x x x"],
            "important_information": "||| \\\\ ~~~ ____",
        },
        NOISY_FORM,
    )
    assert cleaned["form_type"] is None
    assert cleaned["important_information"] is None
    assert any("noisy" in error.lower() or "too noisy" in error.lower() for error in errors)


def test_clean_form_keeps_grounded_fields() -> None:
    cleaned, _errors = clean_form(
        {
            "form_type": "Leave Request",
            "field_names": ["Employee name", "Department"],
            "field_values": ["Ada Lovelace", "Research"],
            "important_information": "Submit this form before the leave starts.",
        },
        CLEAN_FORM,
    )
    assert cleaned["form_type"] == "Leave Request"
    assert cleaned["field_values"] == ["Ada Lovelace", "Research"]


def test_invoice_cleaning_is_unchanged_on_clean_invoice_text() -> None:
    ocr = "Supplier: ACME SA\nInvoice number: FAC-001\nInvoice date: 2026-12-05\nCurrency: EUR"
    cleaned, _errors = clean_invoice(
        {
            "supplier": "ACME SA",
            "invoice_number": "FAC-001",
            "invoice_date": "2026-12-05",
            "due_date": None,
            "total_before_tax": None,
            "tax_amount": None,
            "total_including_tax": None,
            "currency": "EUR",
        },
        ocr,
    )
    assert cleaned["supplier"] == "ACME SA"
    assert cleaned["invoice_number"] == "FAC-001"
    assert cleaned["due_date"] is None
