"""Optional model endpoints. Production idp is never used."""

from __future__ import annotations


def test_model_status_lists_optional_engines(client) -> None:
    response = client.get("/api/models/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["paddleocr"]["default"] is False
    assert "layoutlmv3" in payload
    assert payload["layoutlmv3"]["integrated_as_production_classifier"] is False
    assert payload["layoutlmv3"]["fine_tune"] is False
    assert payload["donut"]["replaces_easyocr"] is False
    assert "celery" in payload


def test_health_exposes_real_model_names(client) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    status = response.json()["details"]["model_status"]
    for name in ("easyocr", "tesseract", "paddleocr", "tfidf_production", "qwen", "layoutlmv3", "donut"):
        assert name in status
        assert status[name]["status"]
    assert status["tfidf_production"]["invoice_trained"] is False
    assert status["layoutlmv3"]["integrated_as_classifier"] is False
    assert status["layoutlmv3"]["fine_tune"] is False
    assert status["donut"]["replaces_easyocr"] is False
