"""Optional model services. Production OCR and classification stay unchanged."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.security.deps import get_current_user
from app.services import documents as document_service
from app.services.async_jobs import celery_status
from app.services.pipeline_adapter import _prepare_environment
from app.services.storage import read_original

router = APIRouter(prefix="/api/models", tags=["models"], dependencies=[Depends(get_current_user)])


@router.get("/status", summary="Statut des moteurs optionnels")
def model_status() -> dict:
    _prepare_environment()
    from ai_engine.document_ai.donut_service import donut_status
    from ai_engine.document_ai.layoutlmv3_service import layoutlmv3_status
    from ai_engine.ocr.paddle_ocr_engine import PaddleOCREngine

    paddle_ok, paddle_detail = PaddleOCREngine().is_available()
    return {
        "paddleocr": {"available": paddle_ok, "detail": paddle_detail, "default": False},
        "layoutlmv3": layoutlmv3_status(),
        "donut": donut_status(),
        "celery": celery_status(),
    }


@router.post("/layoutlmv3/{document_id}", summary="Analyse LayoutLMv3 secondaire")
def run_layoutlmv3(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document = document_service.load_document(db, document_id)
    path = read_original(document.storage_path)
    _prepare_environment()
    from ai_engine.document_ai.layoutlmv3_service import analyze_layoutlmv3

    result = analyze_layoutlmv3(str(path))
    result["document_id"] = str(document.id)
    result["production_classifier"] = "tfidf"
    return result


@router.post("/donut/{document_id}", summary="Lancer Donut comme moteur alternatif")
def run_donut(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document_service.load_document(db, document_id)
    status = celery_status()
    if status.get("celery"):
        from app.tasks import donut_infer_task

        async_result = donut_infer_task.delay(str(document_id))
        return {
            "queued": True,
            "task_id": async_result.id,
            "document_id": str(document_id),
            "engine": "donut",
            "replaces_easyocr": False,
        }
    document = document_service.load_document(db, document_id)
    path = read_original(document.storage_path)
    _prepare_environment()
    from ai_engine.document_ai.donut_service import run_donut_on_file

    result = run_donut_on_file(str(path))
    result["queued"] = False
    result["document_id"] = str(document_id)
    return result
