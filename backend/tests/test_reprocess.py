"""Secure reprocess keeps previous results, human corrections, and validation."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID

from app.models import Document, ExtractedField, ProcessingResult
from app.services import pipeline_adapter


def _seed_validated_invoice(db, client, fixtures_dir: Path) -> dict:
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
    patched = client.patch(
        f"/api/documents/{uploaded['id']}/fields",
        json={"fields": [{"field_name": "due_date", "corrected_value": "2026-12-20"}]},
    )
    assert patched.status_code == 200, patched.text
    reviewed = client.patch(
        f"/api/documents/{uploaded['id']}/status",
        json={"status": "validated", "comment": "Echeance corrigee"},
    )
    assert reviewed.status_code == 200, reviewed.text
    return uploaded


def test_reprocess_requires_confirm(client, db, fixtures_dir: Path) -> None:
    uploaded = _seed_validated_invoice(db, client, fixtures_dir)
    refused = client.post(
        f"/api/documents/{uploaded['id']}/reprocess",
        json={"confirm": False, "wait": True},
    )
    assert refused.status_code == 403


def test_reprocess_keeps_correction_validation_and_previous_run(
    client, db, fixtures_dir: Path, monkeypatch
) -> None:
    uploaded = _seed_validated_invoice(db, client, fixtures_dir)

    def fake_pipeline(file_path, document_type=None, ocr_engine=None):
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
        return {
            "document_type": "invoice",
            "source_name": "sample_invoice.pdf",
            "extracted_text": "INVOICE Supplier: ACME SA Invoice number: FAC-001 due rerun",
            "extracted_data": extracted,
            "processing_status": "partial",
            "errors": [],
            "ocr": {"engine": "easyocr", "full_text": "INVOICE", "pages": []},
            "classification": {"final_document_type": "invoice"},
            "field_evidence": {"supplier": "Supplier: ACME SA"},
        }

    monkeypatch.setattr(pipeline_adapter, "run_pipeline", fake_pipeline)
    monkeypatch.setattr("app.services.documents.run_pipeline", fake_pipeline)
    monkeypatch.setattr("app.services.pipeline_adapter.run_pipeline", fake_pipeline)

    response = client.post(
        f"/api/documents/{uploaded['id']}/reprocess",
        json={"confirm": True, "wait": True},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["workflow_status"] == "validated"
    assert body["validated_at"] is not None
    assert body["extracted_data"]["due_date"] == "2026-12-20"
    assert any(item["field_name"] == "due_date" for item in body["corrections"])
    db.expire_all()
    document = db.get(Document, UUID(uploaded["id"]))
    assert len(document.results) == 2
    assert {item.run_number for item in document.results} == {1, 2}
    first = next(item for item in document.results if item.run_number == 1)
    assert first.extracted_data["due_date"] is None
    assert document.status == "validated"
