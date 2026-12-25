"""Endpoint tests with synthetic files and PostgreSQL. AI is not simulated."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image


def _png_bytes() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (32, 32), color=(255, 255, 255)).save(buffer, format="PNG")
    return buffer.getvalue()


def _jpeg_bytes() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (32, 32), color=(240, 240, 240)).save(buffer, format="JPEG")
    return buffer.getvalue()


def test_health_and_swagger(client) -> None:
    health = client.get("/api/health")
    assert health.status_code == 200
    payload = health.json()
    assert payload["database"] == "ok"
    assert "pipeline" in payload

    docs = client.get("/docs")
    assert docs.status_code == 200
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    paths = openapi.json()["paths"]
    for required in (
        "/api/documents/upload",
        "/api/documents",
        "/api/documents/{document_id}",
        "/api/documents/{document_id}/process",
        "/api/documents/{document_id}/reprocess",
        "/api/documents/{document_id}/result",
        "/api/documents/{document_id}/status",
        "/api/documents/{document_id}/fields",
        "/api/documents/{document_id}/corrections",
        "/api/dashboard/stats",
        "/api/health",
        "/api/workflows/summary",
        "/api/notifications",
        "/api/documents/{document_id}/workflow",
    ):
        assert required in paths


def test_upload_pdf_without_processing(client, fixtures_dir: Path) -> None:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    response = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["id"]
    assert body["source_name"] == "sample_invoice.pdf"
    assert body["workflow_status"] == "uploaded"
    assert body["status"] == "uploaded"
    assert body["result"] is None

    listed = client.get("/api/documents")
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    detail = client.get(f"/api/documents/{body['id']}")
    assert detail.status_code == 200
    original = client.get(f"/api/documents/{body['id']}/file")
    assert original.status_code == 200
    assert original.content.startswith(b"%PDF")


def test_upload_png_and_jpg(client) -> None:
    png = client.post(
        "/api/documents/upload",
        files={"file": ("scan.png", _png_bytes(), "image/png")},
        data={"auto_process": "false"},
    )
    jpg = client.post(
        "/api/documents/upload",
        files={"file": ("scan.jpg", _jpeg_bytes(), "image/jpeg")},
        data={"auto_process": "false"},
    )
    assert png.status_code == 201, png.text
    assert jpg.status_code == 201, jpg.text
    assert png.json()["mime_type"] == "image/png"
    assert jpg.json()["mime_type"] == "image/jpeg"


def test_reject_invalid_uploads(client) -> None:
    txt = client.post(
        "/api/documents/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
        data={"auto_process": "false"},
    )
    assert txt.status_code == 415
    assert "Formats acceptés" in txt.json()["detail"]

    json_file = client.post(
        "/api/documents/upload",
        files={"file": ("payload.json", b'{"a":1}', "application/json")},
        data={"auto_process": "false"},
    )
    assert json_file.status_code == 415
    assert ".json" in json_file.json()["detail"]

    fake_pdf = client.post(
        "/api/documents/upload",
        files={"file": ("malware.pdf", b"MZ not a pdf", "application/pdf")},
        data={"auto_process": "false"},
    )
    assert fake_pdf.status_code == 415

    empty = client.post(
        "/api/documents/upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
        data={"auto_process": "false"},
    )
    assert empty.status_code == 400


def test_status_requires_processing_and_never_autovalidates(client, fixtures_dir: Path) -> None:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    uploaded = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    ).json()
    refused = client.patch(
        f"/api/documents/{uploaded['id']}/status",
        json={"status": "validated"},
    )
    assert refused.status_code == 409

    missing = client.get("/api/documents/00000000-0000-0000-0000-000000000000")
    assert missing.status_code == 404


def test_delete_requires_confirmation(client, fixtures_dir: Path) -> None:
    pdf = (fixtures_dir / "blank_document.pdf").read_bytes()
    uploaded = client.post(
        "/api/documents/upload",
        files={"file": ("blank_document.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    ).json()
    denied = client.delete(f"/api/documents/{uploaded['id']}")
    assert denied.status_code == 403
    still = client.get(f"/api/documents/{uploaded['id']}")
    assert still.status_code == 200

    deleted = client.delete(f"/api/documents/{uploaded['id']}?confirm=true")
    assert deleted.status_code == 200
    gone = client.get(f"/api/documents/{uploaded['id']}")
    assert gone.status_code == 404


def test_duplicate_file_is_detected_without_inventing_fields(client, fixtures_dir: Path) -> None:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    first = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    )
    second = client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    )
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text
    detail = client.get(f"/api/documents/{second.json()['id']}")
    assert detail.status_code == 200
    duplicates = detail.json()["duplicates"]
    assert duplicates["is_duplicate"] is True
    assert duplicates["same_file"]
    assert duplicates["same_file"][0]["id"] == first.json()["id"]


def test_dashboard_reads_postgres(client, fixtures_dir: Path) -> None:
    pdf = (fixtures_dir / "sample_invoice.pdf").read_bytes()
    client.post(
        "/api/documents/upload",
        files={"file": ("sample_invoice.pdf", pdf, "application/pdf")},
        data={"auto_process": "false"},
    )
    stats = client.get("/api/dashboard/stats")
    assert stats.status_code == 200
    body = stats.json()
    assert body["total_documents"] == 1
    assert body["pending"] == 1
    assert body["validated"] == 0
    assert body["processed"] == 0
