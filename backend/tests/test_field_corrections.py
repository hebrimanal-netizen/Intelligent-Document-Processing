"""Human field correction tests. Extraction values are stored, not simulated as OCR."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

from app.models import Document, ExtractedField, ProcessingResult


def _seed_processed_invoice(db, client, fixtures_dir: Path) -> dict:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    uploaded = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    ).json()
    db.expire_all()
    document = db.get(Document, UUID(uploaded["id"]))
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
    result = ProcessingResult(
        document_id=document.id,
        run_number=1,
        document_type="invoice",
        processing_status="partial",
        ocr_text="INVOICE Supplier: ACME SA Invoice number: FAC-001",
        extracted_data=extracted,
        missing_fields=["due_date"],
        errors=[],
        field_evidence={"supplier": "Supplier: ACME SA"},
        pipeline_payload={
            "document_type": "invoice",
            "extracted_text": "INVOICE Supplier: ACME SA Invoice number: FAC-001",
            "extracted_data": extracted,
            "processing_status": "partial",
            "field_evidence": {"supplier": "Supplier: ACME SA"},
            "ocr": {"engine": "easyocr", "full_text": "INVOICE", "pages": []},
        },
    )
    db.add(result)
    db.flush()
    for name, value in extracted.items():
        db.add(
            ExtractedField(
                result_id=result.id,
                field_name=name,
                field_value=value,
                is_missing=value is None,
                evidence="Supplier: ACME SA" if name == "supplier" else None,
            )
        )
    document.document_type = "invoice"
    document.processing_status = "partial"
    document.status = "pending_review"
    db.commit()
    return uploaded


def test_correction_requires_processing(client, fixtures_dir: Path) -> None:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    uploaded = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    ).json()
    refused = client.patch(
        f"/api/documents/{uploaded['id']}/fields",
        json={"fields": [{"field_name": "supplier", "corrected_value": "ACME CORRIGE"}]},
    )
    assert refused.status_code == 409


def test_human_correction_keeps_original_and_persists(client, db, fixtures_dir: Path) -> None:
    uploaded = _seed_processed_invoice(db, client, fixtures_dir)
    patched = client.patch(
        f"/api/documents/{uploaded['id']}/fields",
        json={
            "fields": [{"field_name": "due_date", "corrected_value": "2026-12-20"}],
            "comment": "Date d'échéance lue sur le document",
        },
    )
    assert patched.status_code == 200, patched.text
    body = patched.json()
    assert body["extracted_data_original"]["due_date"] is None
    assert body["extracted_data"]["due_date"] == "2026-12-20"
    assert body["result"]["extracted_data"]["due_date"] is None
    assert any(item["field_name"] == "due_date" for item in body["corrections"])
    due = next(item for item in body["extracted_fields"] if item["field_name"] == "due_date")
    assert due["original_value"] is None
    assert due["corrected_value"] == "2026-12-20"
    assert due["corrected"] is True
    assert "due_date" not in body["missing_fields"]

    reread = client.get(f"/api/documents/{uploaded['id']}")
    assert reread.status_code == 200
    stored = reread.json()
    assert stored["extracted_data"]["due_date"] == "2026-12-20"
    assert stored["extracted_data_original"]["due_date"] is None

    history = client.get(f"/api/documents/{uploaded['id']}/corrections")
    assert history.status_code == 200
    payload = history.json()
    assert payload["extracted_data"]["due_date"] == "2026-12-20"
    assert payload["corrections"][0]["original_value"] is None
    assert payload["corrections"][0]["corrected_value"] == "2026-12-20"

    reviewed = client.patch(
        f"/api/documents/{uploaded['id']}/status",
        json={"status": "validated", "comment": "Champs contrôlés"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["workflow_status"] == "validated"


def test_unknown_field_is_rejected(client, db, fixtures_dir: Path) -> None:
    uploaded = _seed_processed_invoice(db, client, fixtures_dir)
    refused = client.patch(
        f"/api/documents/{uploaded['id']}/fields",
        json={"fields": [{"field_name": "invented_field", "corrected_value": "x"}]},
    )
    assert refused.status_code == 400
