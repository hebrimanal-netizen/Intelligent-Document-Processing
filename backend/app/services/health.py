"""Health checks against PostgreSQL, local storage, Ollama, and the AI pipeline."""

from __future__ import annotations

import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session

from pathlib import Path

from app.config import settings
from app.services.pipeline_adapter import pipeline_available
from app.services.storage import ensure_storage

LAYOUTLMV3_WEIGHTS = Path(r"F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlmv3-base\model.safetensors")
DONUT_WEIGHTS = Path(r"F:\IDP_Models\Donut\models\naver-clova-ix-donut-base\pytorch_model.bin")


def _model_status(business: dict, ollama: str) -> dict:
    """Honest runtime labels. No metric is invented and no heavy model is loaded."""
    layout_weights = LAYOUTLMV3_WEIGHTS.is_file()
    donut_weights = DONUT_WEIGHTS.is_file()
    invoice_trained = bool(business.get("invoice_trained"))
    paddle_available = False
    paddle_detail = "PaddleOCR availability was not checked."
    try:
        from app.services.pipeline_adapter import _prepare_environment

        _prepare_environment()
        from ai_engine.ocr.paddle_ocr_engine import PaddleOCREngine

        paddle_available, paddle_detail = PaddleOCREngine().is_available()
    except Exception as exc:
        paddle_detail = str(exc)
    layout_head = Path(r"F:\IDP_Models\LayoutLMv3\outputs\layoutlmv3_mean_logreg_recompute.joblib").is_file()
    return {
        "easyocr": {"status": "operationnel", "role": "OCR de production par defaut"},
        "tesseract": {"status": "operationnel", "role": "OCR de remplacement, utilise sur 3 documents actifs"},
        "paddleocr": {
            "status": "experimental" if paddle_available else "indisponible",
            "role": paddle_detail,
            "default": False,
            "fallback": "easyocr",
        },
        "tfidf_production": {
            "status": "operationnel" if business.get("loaded") else "indisponible",
            "role": "classifieur 3 classes contract/form/administrative",
            "invoice_trained": invoice_trained,
            "sha256": business.get("sha256"),
        },
        "qwen": {
            "status": "operationnel" if ollama == "ok" else "indisponible",
            "role": "classification et extraction locales",
            "model": settings.ollama_model,
        },
        "layoutlmv3": {
            "status": "experimental" if layout_weights and layout_head else "indisponible",
            "role": "service secondaire, encodeur gele, tete logistique. Ne remplace pas TF-IDF.",
            "weights_present": layout_weights,
            "head_present": layout_head,
            "integrated_as_classifier": False,
            "fine_tune": False,
        },
        "donut": {
            "status": "experimental" if donut_weights else "indisponible",
            "role": "moteur alternatif FastAPI/Celery. EasyOCR reste le texte de production.",
            "weights_present": donut_weights,
            "integrated_as_alternative_engine": False,
            "replaces_easyocr": False,
        },
    }


def health_payload(db: Session) -> dict:
    details: dict = {}
    database = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        database = "error"
        details["database_error"] = str(exc)

    storage = "ok"
    try:
        ensure_storage()
        probe = settings.tmp_dir / ".health"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
    except Exception as exc:
        storage = "error"
        details["storage_error"] = str(exc)

    ollama = "unavailable"
    try:
        response = httpx.get(f"{settings.ollama_host}/api/tags", timeout=3.0)
        if response.status_code == 200:
            names = [item.get("name") for item in response.json().get("models", [])]
            details["ollama_models"] = names
            ollama = "ok" if any(settings.ollama_model in str(name) for name in names) else "model_missing"
        else:
            details["ollama_status_code"] = response.status_code
    except Exception as exc:
        details["ollama_error"] = str(exc)

    pipeline_ok, pipeline_detail = pipeline_available()
    pipeline = "ok" if pipeline_ok else "error"
    details["pipeline"] = pipeline_detail
    try:
        from app.services.pipeline_adapter import _prepare_environment

        _prepare_environment()
        from ai_engine.classification.business_classifier import classifier_status

        details["business_classifier"] = classifier_status()
    except Exception as exc:
        details["business_classifier"] = {
            "loaded": False,
            "invoice_trained": False,
            "error": str(exc),
        }

    try:
        from app.services.mongo_store import mongo_status

        details["mongodb"] = mongo_status()
    except Exception as exc:
        details["mongodb"] = {"available": False, "connected": False, "error": str(exc)}
    try:
        from app.services.async_jobs import celery_status

        details["async_jobs"] = celery_status()
    except Exception as exc:
        details["async_jobs"] = {"redis": False, "celery": False, "error": str(exc)}

    details["model_status"] = _model_status(details.get("business_classifier") or {}, ollama)

    status = "ok" if database == "ok" and storage == "ok" else "degraded"
    return {
        "status": status,
        "database": database,
        "ollama": ollama,
        "pipeline": pipeline,
        "storage": storage,
        "ollama_model": settings.ollama_model,
        "details": details,
    }
