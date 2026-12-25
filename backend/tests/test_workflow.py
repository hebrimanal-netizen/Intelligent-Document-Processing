"""Workflow mapping tests. No confidence score is invented."""

from __future__ import annotations

from app.services.fields import compute_missing_fields, decide_workflow_status


def test_unknown_is_pending_review_not_a_category() -> None:
    status = decide_workflow_status(
        {
            "processing_status": "partial",
            "document_type": "unknown",
            "extracted_data": {},
            "errors": ["document_type is unknown. No schema was extracted."],
        }
    )
    assert status == "pending_review"
    assert status != "validated"


def test_failed_pipeline_is_failed() -> None:
    status = decide_workflow_status(
        {
            "processing_status": "failed",
            "document_type": "unknown",
            "extracted_data": {},
            "errors": ["OCR produced no usable text."],
        }
    )
    assert status == "failed"


def test_missing_invoice_fields_need_review() -> None:
    extracted = {
        "supplier": "ACME SA",
        "invoice_number": "FAC-001",
        "invoice_date": "2026-12-05",
        "due_date": None,
        "total_before_tax": 10000,
        "tax_amount": 2000,
        "total_including_tax": 12000,
        "currency": "EUR",
    }
    missing = compute_missing_fields("invoice", extracted)
    assert missing == ["due_date"]
    status = decide_workflow_status(
        {
            "processing_status": "partial",
            "document_type": "invoice",
            "extracted_data": extracted,
            "errors": [],
        }
    )
    assert status == "pending_review"


def test_complete_invoice_is_processed_never_validated() -> None:
    extracted = {
        "supplier": "ACME SA",
        "invoice_number": "FAC-001",
        "invoice_date": "2026-12-05",
        "due_date": "2026-12-20",
        "total_before_tax": 10000,
        "tax_amount": 2000,
        "total_including_tax": 12000,
        "currency": "EUR",
    }
    status = decide_workflow_status(
        {
            "processing_status": "partial",
            "document_type": "invoice",
            "extracted_data": extracted,
            "errors": [],
        }
    )
    assert status == "processed"
