"""Document upload, listing, processing, review, download, and deletion."""

from __future__ import annotations

import logging
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal, get_db
from app.exceptions import AppError
from app.schemas import (
    DocumentDetail,
    DocumentListResponse,
    DocumentSummary,
    FieldCorrectionRequest,
    ProcessRequest,
    ReprocessRequest,
    StatusUpdateRequest,
)
from app.security.deps import get_current_user
from app.services import corrections as correction_service
from app.services import documents as document_service

router = APIRouter(prefix="/api/documents", tags=["documents"], dependencies=[Depends(get_current_user)])
logger = logging.getLogger(__name__)


def _enqueue_or_background(
    background_tasks: BackgroundTasks,
    document_id: UUID,
    document_type: str | None,
    ocr_engine: str | None,
    *,
    reprocess: bool,
) -> dict:
    try:
        from app.services.async_jobs import celery_status, enqueue_process, enqueue_reprocess

        status = celery_status()
        if status.get("celery"):
            if reprocess:
                return enqueue_reprocess(str(document_id), document_type, ocr_engine)
            return enqueue_process(str(document_id), document_type, ocr_engine)
    except Exception:
        logger.exception("celery_enqueue_failed")
    if reprocess:
        background_tasks.add_task(_run_reprocessing, document_id, document_type, ocr_engine)
    else:
        background_tasks.add_task(_run_processing, document_id, document_type, ocr_engine)
    return {"queued": True, "backend": "fastapi_background"}


def _run_processing(
    document_id: UUID,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> None:
    db = SessionLocal()
    try:
        document_service.process_document_record(
            db, document_id, document_type=document_type, ocr_engine=ocr_engine
        )
    except Exception:
        logger.exception("background_processing_failed")
    finally:
        db.close()


def _run_reprocessing(
    document_id: UUID,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> None:
    db = SessionLocal()
    try:
        document_service.reprocess_document_record(
            db,
            document_id,
            confirm=True,
            document_type=document_type,
            ocr_engine=ocr_engine,
        )
    except Exception:
        logger.exception("background_reprocessing_failed")
    finally:
        db.close()


@router.post(
    "/upload",
    response_model=DocumentDetail,
    status_code=201,
    summary="Uploader un document PDF, PNG ou JPG",
)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="Document PDF, PNG ou JPG"),
    auto_process: bool | None = Form(default=None),
    wait: bool = Form(default=True),
    db: Session = Depends(get_db),
) -> dict:
    content = await file.read()
    document = document_service.create_document(db, file.filename, content)
    should_process = settings.upload_auto_process if auto_process is None else auto_process
    if should_process:
        if wait:
            document = document_service.process_document_record(db, document.id)
        else:
            _enqueue_or_background(background_tasks, document.id, None, None, reprocess=False)
            document = document_service.load_document(db, document.id)
    return document_service.serialize_detail(document, db)


@router.get("", response_model=DocumentListResponse, summary="Lister les documents")
def list_documents(db: Session = Depends(get_db)) -> dict:
    items = [document_service.serialize_document(item) for item in document_service.list_documents(db)]
    return {"items": items, "documents": items, "total": len(items)}


@router.get("/{document_id}", response_model=DocumentDetail, summary="Consulter un document")
def get_document(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document = document_service.load_document(db, document_id)
    return document_service.serialize_detail(document, db)


@router.post("/{document_id}/process", summary="Lancer le pipeline IA réel")
def process_document(
    document_id: UUID,
    background_tasks: BackgroundTasks,
    payload: ProcessRequest | None = None,
    wait: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    request = payload or ProcessRequest(wait=wait)
    document_service.load_document(db, document_id)
    if request.wait:
        document = document_service.process_document_record(
            db,
            document_id,
            document_type=request.document_type,
            ocr_engine=request.ocr_engine,
        )
        return document_service.serialize_detail(document, db)
    queued = _enqueue_or_background(
        background_tasks, document_id, request.document_type, request.ocr_engine, reprocess=False
    )
    document = document_service.load_document(db, document_id)
    body = document_service.serialize_detail(document, db)
    body["async_job"] = queued
    return JSONResponse(status_code=202, content=body)


@router.post("/{document_id}/reprocess", summary="Retraiter en conservant l'ancienne version et les corrections")
def reprocess_document(
    document_id: UUID,
    background_tasks: BackgroundTasks,
    payload: ReprocessRequest | None = None,
    wait: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    request = payload or ReprocessRequest(wait=wait)
    document_service.load_document(db, document_id)
    if request.wait:
        document = document_service.reprocess_document_record(
            db,
            document_id,
            confirm=request.confirm,
            document_type=request.document_type,
            ocr_engine=request.ocr_engine,
        )
        return document_service.serialize_detail(document, db)
    if not request.confirm:
        raise AppError(
            "Le retraitement exige confirm=true.",
            status_code=403,
            code="forbidden",
        )
    queued = _enqueue_or_background(
        background_tasks, document_id, request.document_type, request.ocr_engine, reprocess=True
    )
    document = document_service.load_document(db, document_id)
    body = document_service.serialize_detail(document, db)
    body["async_job"] = queued
    return JSONResponse(status_code=202, content=body)


@router.get("/{document_id}/mongo", summary="Relire la copie MongoDB OCR et JSON")
def get_mongo_copy(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document_service.load_document(db, document_id)
    from app.services.mongo_store import read_document_copies

    return read_document_copies(str(document_id))


@router.get("/{document_id}/result", summary="Lire le résultat du pipeline")
def get_result(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document = document_service.load_document(db, document_id)
    result = document_service.latest_result(document)
    body = document_service.serialize_detail(document, db)
    if result is None:
        body["result"] = None
        body["detail_message"] = "Aucun résultat de traitement n'est encore enregistré."
    return body


@router.patch("/{document_id}/status", response_model=DocumentDetail, summary="Décision humaine")
def patch_status(
    document_id: UUID,
    payload: StatusUpdateRequest,
    db: Session = Depends(get_db),
) -> dict:
    document = document_service.update_workflow_status(
        db, document_id, payload.status, payload.comment
    )
    return document_service.serialize_detail(document, db)


@router.get("/{document_id}/corrections", summary="Historique des corrections humaines")
def list_corrections(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document = document_service.load_document(db, document_id)
    return {
        "document_id": str(document.id),
        "corrections": correction_service.serialize_corrections(document),
        "extracted_data_original": correction_service.original_extracted_data(document),
        "extracted_data": correction_service.current_extracted_data(document),
    }


@router.patch("/{document_id}/fields", response_model=DocumentDetail, summary="Corriger des champs extraits")
def patch_fields(
    document_id: UUID,
    payload: FieldCorrectionRequest,
    db: Session = Depends(get_db),
) -> dict:
    document = correction_service.apply_field_corrections(
        db,
        document_id,
        [item.model_dump() for item in payload.fields],
        payload.comment,
    )
    return document_service.serialize_detail(document, db)


@router.get("/{document_id}/download", summary="Télécharger le JSON de résultat")
def download_result(document_id: UUID, db: Session = Depends(get_db)):
    document = document_service.load_document(db, document_id)
    result = document_service.latest_result(document)
    if result is None or result.pipeline_payload is None:
        raise AppError("Aucun résultat à télécharger.", status_code=404, code="result_missing")
    return JSONResponse(
        content=result.pipeline_payload,
        headers={
            "Content-Disposition": f'attachment; filename="{document.id}.json"',
        },
    )


@router.get("/{document_id}/file", summary="Télécharger le fichier original")
def download_original(document_id: UUID, db: Session = Depends(get_db)):
    document, path = document_service.original_file(db, document_id)
    return FileResponse(
        path,
        media_type=document.mime_type,
        filename=document.original_filename,
    )


@router.get("/{document_id}/original", summary="Prévisualiser le fichier original")
def preview_original(document_id: UUID, db: Session = Depends(get_db)):
    document, path = document_service.original_file(db, document_id)
    return FileResponse(
        path,
        media_type=document.mime_type,
        filename=document.original_filename,
        content_disposition_type="inline",
    )


@router.delete("/{document_id}", summary="Suppression contrôlée")
def delete_document(
    document_id: UUID,
    confirm: bool = Query(default=False),
    delete_original: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> dict:
    document_service.delete_document(
        db, document_id, confirm=confirm, delete_original_file=delete_original
    )
    return {
        "id": str(document_id),
        "deleted": True,
        "original_deleted": bool(delete_original and confirm),
    }
