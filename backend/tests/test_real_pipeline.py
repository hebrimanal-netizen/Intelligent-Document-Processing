"""Real AI integration tests. EasyOCR and local Ollama are called. Nothing is mocked."""

from __future__ import annotations

from pathlib import Path

import pytest


pytestmark = pytest.mark.real_ai


def _upload_and_process(client, path: Path, content_type: str) -> dict:
    response = client.post(
        "/api/documents/upload",
        files={"file": (path.name, path.read_bytes(), content_type)},
        data={"auto_process": "true", "wait": "true"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_real_invoice_pdf(client, fixtures_dir: Path) -> None:
    body = _upload_and_process(client, fixtures_dir / "sample_invoice.pdf", "application/pdf")
    result = body["result"]
    assert result is not None
    assert result["ocr"]["engine"] == "easyocr"
    assert result["document_type"] in {"invoice", "contract", "form", "administrative", "unknown"}
    assert "keywords" in result
    assert body["workflow_status"] != "validated"
    if result["document_type"] == "invoice":
        assert "supplier" in result["extracted_data"]
        stored = client.get(f"/api/documents/{body['id']}/result")
        assert stored.status_code == 200
        assert stored.json()["result"]["extracted_text"] == result["extracted_text"]
    reviewed = client.patch(
        f"/api/documents/{body['id']}/status",
        json={"status": "validated", "comment": "Revue humaine de test"},
    )
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["workflow_status"] == "validated"
    stats = client.get("/api/dashboard/stats").json()
    assert stats["validated"] >= 1


def test_real_invoice_png(client, fixtures_dir: Path) -> None:
    body = _upload_and_process(client, fixtures_dir / "sample_invoice_rendered.png", "image/png")
    result = body["result"]
    assert result is not None
    assert result["ocr"]["engine"] == "easyocr"
    assert isinstance(result["extracted_text"], str)
    assert body["workflow_status"] in {"processed", "pending_review", "failed"}


def _assert_real_category(client, fixtures_dir: Path, filename: str, expected_type: str) -> dict:
    body = _upload_and_process(client, fixtures_dir / filename, "application/pdf")
    result = body["result"]
    assert result is not None
    assert result["ocr"]["engine"] == "easyocr"
    assert result["extracted_text"].strip()
    assert result["document_type"] == expected_type
    assert body["category"] == expected_type
    stored = client.get(f"/api/documents/{body['id']}/result")
    assert stored.status_code == 200
    workflow = client.get(f"/api/documents/{body['id']}/workflow")
    assert workflow.status_code == 200
    payload = workflow.json()
    assert payload.get("executed") is True or payload.get("history") or payload.get("workflow_status")
    return body


def test_real_generated_contract_e2e(client, fixtures_dir: Path) -> None:
    body = _assert_real_category(client, fixtures_dir, "generated_contract.pdf", "contract")
    assert "contract_title" in (body["result"]["extracted_data"] or {})


def test_real_generated_form_e2e(client, fixtures_dir: Path) -> None:
    body = _assert_real_category(client, fixtures_dir, "generated_form.pdf", "form")
    assert "form_type" in (body["result"]["extracted_data"] or {})


def test_real_generated_administrative_e2e(client, fixtures_dir: Path) -> None:
    body = _assert_real_category(client, fixtures_dir, "generated_administrative.pdf", "administrative")
    assert "reference" in (body["result"]["extracted_data"] or {})


def test_real_blank_document_fails_without_invented_fields(client, fixtures_dir: Path) -> None:
    body = _upload_and_process(client, fixtures_dir / "blank_document.pdf", "application/pdf")
    result = body["result"]
    assert result is not None
    assert result["processing_status"] == "failed"
    assert body["workflow_status"] == "failed"
    extracted = result.get("extracted_data") or {}
    assert all(value is None for value in extracted.values()) or extracted == {}
