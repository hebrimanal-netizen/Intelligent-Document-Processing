"""Workflow validation tests. Missing fields stay missing. Nothing is invented."""

from __future__ import annotations

from app.services.workflows import validate_extracted_fields


def test_invoice_totals_inconsistency_is_detected() -> None:
    report = validate_extracted_fields(
        "invoice",
        {
            "supplier": "ACME SA",
            "invoice_number": "FAC-001",
            "invoice_date": "2026-12-05",
            "due_date": None,
            "total_before_tax": 10000,
            "tax_amount": 2000,
            "total_including_tax": 999,
            "currency": "EUR",
        },
    )
    assert report["status"] == "needs_review"
    assert "due_date" in report["missing_fields"]
    assert report["inconsistencies"]
    assert report["absent_fields_remain_null"] is True


def test_complete_consistent_invoice_passes_auto_validation() -> None:
    report = validate_extracted_fields(
        "invoice",
        {
            "supplier": "ACME SA",
            "invoice_number": "FAC-001",
            "invoice_date": "2026-12-05",
            "due_date": "2026-12-20",
            "total_before_tax": 10000,
            "tax_amount": 2000,
            "total_including_tax": 12000,
            "currency": "EUR",
        },
    )
    assert report["status"] == "ok"
    assert report["missing_fields"] == []
    assert report["inconsistencies"] == []


def test_unknown_is_refused_not_validated() -> None:
    report = validate_extracted_fields("unknown", {})
    assert report["status"] == "refused"


def test_due_date_before_invoice_date_is_inconsistent() -> None:
    report = validate_extracted_fields(
        "invoice",
        {
            "supplier": "ACME SA",
            "invoice_number": "FAC-001",
            "invoice_date": "2026-12-20",
            "due_date": "2026-12-05",
            "total_before_tax": 10000,
            "tax_amount": 2000,
            "total_including_tax": 12000,
            "currency": "EUR",
        },
    )
    assert report["status"] == "needs_review"
    assert any("due_date" in item for item in report["inconsistencies"])


def test_duplicate_upload_is_signaled(client, fixtures_dir) -> None:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    first = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    )
    second = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice_copy.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    )
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text
    ran = client.post(f"/api/documents/{second.json()['id']}/workflow/run")
    assert ran.status_code == 200, ran.text
    payload = ran.json()
    duplicates = payload["validation"]["duplicates"]
    assert duplicates["is_duplicate"] is True
    assert duplicates["same_file"]
    assert "duplicate" in payload["signals"]
    assert payload["validation"]["status"] != "ok"
