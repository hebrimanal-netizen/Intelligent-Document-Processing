"""Celery tasks that run the real document pipeline."""

from __future__ import annotations

from uuid import UUID

from app.celery_app import celery_app
from app.database import SessionLocal
from app.services import documents as document_service


@celery_app.task(name="idp.ping")
def ping_task() -> dict:
    return {"pong": True, "worker": "celery"}


@celery_app.task(
    bind=True,
    name="idp.retry_probe",
    autoretry_for=(ConnectionError,),
    retry_backoff=False,
    retry_kwargs={"max_retries": 2, "countdown": 1},
)
def retry_probe_task(self) -> dict:
    """Raise ConnectionError on the first attempt so Celery retry is observable."""
    attempt = int(self.request.retries) + 1
    if self.request.retries < 1:
        raise ConnectionError(f"retry_probe_forced_connection_error attempt={attempt}")
    return {"ok": True, "attempts": attempt, "retries": int(self.request.retries)}


@celery_app.task(
    bind=True,
    name="idp.process_document",
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 2},
)
def process_document_task(
    self,
    document_id: str,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> dict:
    db = SessionLocal()
    try:
        document = document_service.process_document_record(
            db,
            UUID(document_id),
            document_type=document_type,
            ocr_engine=ocr_engine,
        )
        return {
            "document_id": str(document.id),
            "status": document.status,
            "processing_status": document.processing_status,
            "document_type": document.document_type,
            "error_message": document.error_message,
        }
    finally:
        db.close()


@celery_app.task(
    bind=True,
    name="idp.reprocess_document",
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 2},
)
def reprocess_document_task(
    self,
    document_id: str,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> dict:
    db = SessionLocal()
    try:
        document = document_service.reprocess_document_record(
            db,
            UUID(document_id),
            confirm=True,
            document_type=document_type,
            ocr_engine=ocr_engine,
        )
        return {
            "document_id": str(document.id),
            "status": document.status,
            "processing_status": document.processing_status,
            "document_type": document.document_type,
            "error_message": document.error_message,
        }
    finally:
        db.close()


@celery_app.task(
    bind=True,
    name="idp.donut_infer",
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 1},
)
def donut_infer_task(self, document_id: str) -> dict:
    db = SessionLocal()
    try:
        document = document_service.load_document(db, UUID(document_id))
        from app.services.pipeline_adapter import _prepare_environment
        from app.services.storage import read_original

        path = read_original(document.storage_path)
        _prepare_environment()
        from ai_engine.document_ai.donut_service import run_donut_on_file

        result = run_donut_on_file(str(path))
        result["document_id"] = document_id
        result["task_id"] = self.request.id
        result["replaces_easyocr"] = False
        return result
    finally:
        db.close()
