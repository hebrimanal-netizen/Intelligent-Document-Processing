"""Document upload, persistence, processing, review, download, and deletion."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.constants import HUMAN_DECISIONS, OFFICIAL_CATEGORIES
from app.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError
from app.models import Document, ExtractedField, FieldCorrection, ProcessingLog, ProcessingResult, utcnow
from app.security.files import (
    detect_mime,
    sanitize_filename,
    sha256_bytes,
    validate_extension,
    validate_magic,
    validate_size,
)
from app.services.fields import compute_missing_fields, decide_workflow_status
from app.services.pipeline_adapter import run_pipeline
from app.services.storage import delete_original, read_original, save_original

logger = logging.getLogger(__name__)


def _log(db: Session, document_id: UUID, event: str, detail: str | None = None) -> None:
    db.add(ProcessingLog(document_id=document_id, event=event, detail=detail))


def get_document(db: Session, document_id: UUID, include_deleted: bool = False) -> Document:
    document = db.get(Document, document_id)
    if document is None or (document.deleted_at is not None and not include_deleted):
        raise NotFoundError()
    return document


def latest_result(document: Document) -> ProcessingResult | None:
    if not document.results:
        return None
    return max(document.results, key=lambda item: item.run_number)


def serialize_document(document: Document, include_result: bool = True) -> dict[str, Any]:
    result = latest_result(document)
    payload = result.pipeline_payload if result is not None else None
    processing_status = document.processing_status
    if document.status == "processing":
        processing_status = "processing"
    elif document.status == "uploaded" and not processing_status:
        processing_status = "pending"
    body: dict[str, Any] = {
        "id": str(document.id),
        "document_id": str(document.id),
        "source_name": document.original_filename,
        "filename": document.original_filename,
        "file_name": document.original_filename,
        "mime_type": document.mime_type,
        "content_type": document.mime_type,
        "size_bytes": document.size_bytes,
        "file_size": document.size_bytes,
        "document_type": document.document_type,
        "category": document.document_type,
        "processing_status": processing_status,
        "workflow_status": document.status,
        "status": document.status,
        "classification_refused": document.classification_refused,
        "missing_fields": (
            list(result.missing_fields or [])
            if result is not None and result.missing_fields is not None
            else compute_missing_fields(
                document.document_type,
                result.extracted_data if result is not None and isinstance(result.extracted_data, dict) else {},
            )
        ),
        "created_at": document.created_at.isoformat() if document.created_at else None,
        "uploaded_at": document.created_at.isoformat() if document.created_at else None,
        "processed_at": document.processed_at.isoformat() if document.processed_at else None,
        "validated_at": document.validated_at.isoformat() if document.validated_at else None,
        "error_message": document.error_message,
    }
    if include_result:
        body["result"] = payload
        original_data = None
        current_data = None
        if result is not None and isinstance(result.extracted_data, dict):
            original_data = dict(result.extracted_data)
        elif payload:
            original_data = payload.get("extracted_data")
        if isinstance(original_data, dict):
            current_data = dict(original_data)
            latest_by_field: dict[str, FieldCorrection] = {}
            for item in sorted(getattr(document, "corrections", []) or [], key=lambda row: row.created_at):
                latest_by_field[item.field_name] = item
            for name, correction in latest_by_field.items():
                current_data[name] = correction.corrected_value
        if payload:
            body["extracted_text"] = payload.get("extracted_text")
            body["extracted_data"] = current_data if current_data is not None else payload.get("extracted_data")
            body["extracted_data_original"] = original_data
            body["keywords"] = payload.get("keywords")
            body["errors"] = payload.get("errors")
            body["ocr"] = payload.get("ocr")
            body["classification"] = payload.get("classification")
            body["field_evidence"] = payload.get("field_evidence")
            body["unexecuted_components"] = payload.get("unexecuted_components")
        elif current_data is not None:
            body["extracted_data"] = current_data
            body["extracted_data_original"] = original_data
    return body


def find_duplicates(db: Session, document: Document) -> dict[str, Any]:
    same_file_rows = list(
        db.scalars(
            select(Document).where(
                Document.deleted_at.is_(None),
                Document.sha256 == document.sha256,
                Document.id != document.id,
            )
        )
    )
    invoice_number = None
    result = latest_result(document)
    if result is not None and isinstance(result.extracted_data, dict):
        invoice_number = result.extracted_data.get("invoice_number")
    same_invoice_rows: list[Document] = []
    if document.document_type == "invoice" and isinstance(invoice_number, str) and invoice_number.strip():
        others = list(
            db.scalars(
                select(Document)
                .options(selectinload(Document.results))
                .where(
                    Document.deleted_at.is_(None),
                    Document.document_type == "invoice",
                    Document.id != document.id,
                )
            ).unique()
        )
        for other in others:
            other_result = latest_result(other)
            data = other_result.extracted_data if other_result is not None else None
            if isinstance(data, dict) and data.get("invoice_number") == invoice_number:
                same_invoice_rows.append(other)
    same_file = [{"id": str(item.id), "filename": item.original_filename} for item in same_file_rows]
    same_invoice = [{"id": str(item.id), "filename": item.original_filename} for item in same_invoice_rows]
    return {
        "same_file": same_file,
        "same_invoice_number": same_invoice,
        "is_duplicate": bool(same_file or same_invoice),
    }


def serialize_detail(document: Document, db: Session | None = None) -> dict[str, Any]:
    body = serialize_document(document, include_result=True)
    result = latest_result(document)
    body["sha256"] = document.sha256
    body["missing_fields"] = list(result.missing_fields or []) if result else []
    body["duplicates"] = find_duplicates(db, document) if db is not None else {
        "same_file": [],
        "same_invoice_number": [],
        "is_duplicate": False,
    }
    latest_by_field: dict[str, FieldCorrection] = {}
    for item in sorted(document.corrections, key=lambda row: row.created_at):
        latest_by_field[item.field_name] = item
    original_data = body.get("extracted_data_original") if isinstance(body.get("extracted_data_original"), dict) else {}
    current_data = body.get("extracted_data") if isinstance(body.get("extracted_data"), dict) else {}
    body["extracted_fields"] = [
        {
            "field_name": field.field_name,
            "field_value": current_data.get(field.field_name, field.field_value),
            "original_value": original_data.get(field.field_name, field.field_value),
            "corrected_value": latest_by_field[field.field_name].corrected_value
            if field.field_name in latest_by_field
            else None,
            "is_missing": field.is_missing,
            "evidence": field.evidence,
            "corrected": field.field_name in latest_by_field,
        }
        for field in (result.fields if result else [])
    ]
    body["corrections"] = [
        {
            "id": str(item.id),
            "field_name": item.field_name,
            "original_value": item.original_value,
            "corrected_value": item.corrected_value,
            "comment": item.comment,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in sorted(document.corrections, key=lambda row: row.created_at)
    ]
    if result is not None:
        body["missing_fields"] = compute_missing_fields(
            document.document_type,
            current_data if current_data else (result.extracted_data or {}),
        )
    body["logs"] = [
        {
            "event": item.event,
            "detail": item.detail,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in sorted(document.logs, key=lambda row: row.created_at)
    ]
    return body


def list_documents(db: Session) -> list[Document]:
    stmt = (
        select(Document)
        .where(Document.deleted_at.is_(None))
        .options(
            selectinload(Document.results).selectinload(ProcessingResult.fields),
            selectinload(Document.logs),
            selectinload(Document.corrections),
            selectinload(Document.notifications),
        )
        .order_by(Document.created_at.desc())
    )
    return list(db.scalars(stmt).unique())


def load_document(db: Session, document_id: UUID) -> Document:
    stmt = (
        select(Document)
        .where(Document.id == document_id, Document.deleted_at.is_(None))
        .options(
            selectinload(Document.results).selectinload(ProcessingResult.fields),
            selectinload(Document.logs),
            selectinload(Document.corrections),
            selectinload(Document.notifications),
        )
    )
    document = db.scalars(stmt).unique().first()
    if document is None:
        raise NotFoundError()
    return document


def create_document(db: Session, filename: str | None, content: bytes) -> Document:
    safe_name = sanitize_filename(filename)
    extension = validate_extension(safe_name)
    validate_size(len(content))
    validate_magic(content, extension)
    mime_type = detect_mime(extension)

    document = Document(
        original_filename=safe_name,
        stored_filename=safe_name,
        storage_path="",
        mime_type=mime_type,
        extension=extension,
        size_bytes=len(content),
        sha256=sha256_bytes(content),
        status="uploaded",
        processing_status=None,
    )
    db.add(document)
    db.flush()
    stored = save_original(document.id, document.stored_filename, content)
    document.storage_path = str(stored)
    _log(db, document.id, "uploaded", f"{safe_name} ({len(content)} octets)")
    db.commit()
    db.refresh(document)
    loaded = load_document(db, document.id)
    duplicates = find_duplicates(db, loaded)
    if duplicates["is_duplicate"]:
        _log(
            db,
            loaded.id,
            "duplicate_detected",
            json.dumps(duplicates, ensure_ascii=False),
        )
        db.commit()
        loaded = load_document(db, loaded.id)
    logger.info("document_uploaded", extra={"document_id": str(document.id), "original_filename": safe_name})
    return loaded


def _persist_pipeline_result(db: Session, document: Document, pipeline_result: dict[str, Any]) -> ProcessingResult:
    run_number = (max((item.run_number for item in document.results), default=0) + 1)
    document_type = pipeline_result.get("document_type")
    extracted_data = pipeline_result.get("extracted_data") or {}
    missing = compute_missing_fields(document_type, extracted_data)
    workflow = decide_workflow_status(pipeline_result)
    refused = document_type not in OFFICIAL_CATEGORIES

    result = ProcessingResult(
        document_id=document.id,
        run_number=run_number,
        document_type=document_type,
        processing_status=str(pipeline_result.get("processing_status") or "failed"),
        ocr_text=str(pipeline_result.get("extracted_text") or ""),
        ocr_payload=pipeline_result.get("ocr"),
        keywords=pipeline_result.get("keywords"),
        extracted_data=extracted_data,
        missing_fields=missing,
        errors=pipeline_result.get("errors") or [],
        classification=pipeline_result.get("classification"),
        field_evidence=pipeline_result.get("field_evidence"),
        pipeline_payload=pipeline_result,
    )
    db.add(result)
    db.flush()

    evidence = pipeline_result.get("field_evidence") or {}
    field_names = list(extracted_data.keys()) if extracted_data else []
    for name in field_names:
        value = extracted_data.get(name)
        db.add(
            ExtractedField(
                result_id=result.id,
                field_name=name,
                field_value=value,
                is_missing=name in missing,
                evidence=evidence.get(name),
            )
        )

    document.document_type = document_type
    document.processing_status = result.processing_status
    document.classification_refused = refused
    document.status = workflow
    document.processed_at = utcnow()
    document.updated_at = utcnow()
    errors = pipeline_result.get("errors") or []
    document.error_message = "; ".join(str(item) for item in errors) if errors else None
    document.validated_at = None
    _log(
        db,
        document.id,
        "processed",
        f"type={document_type}; pipeline={result.processing_status}; workflow={workflow}",
    )
    return result


def reprocess_document_record(
    db: Session,
    document_id: UUID,
    *,
    confirm: bool,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> Document:
    """Re-run the pipeline while keeping previous results, corrections, and human decisions.

    confirm=true is required. The previous ProcessingResult stays stored under its
    run_number. Human field corrections stay attached to the document. A previous
    validated or rejected decision is restored after the new run.
    """
    if not confirm:
        raise ForbiddenError(
            "Le retraitement exige confirm=true. L'ancienne version et les corrections humaines sont conservées seulement avec cette confirmation."
        )
    document = load_document(db, document_id)
    if not document.results:
        raise ConflictError("Aucun résultat précédent n'existe. Utiliser POST /process pour le premier traitement.")
    previous_status = document.status
    previous_validated_at = document.validated_at
    previous_run = latest_result(document)
    previous_run_number = previous_run.run_number if previous_run is not None else 0
    _log(
        db,
        document.id,
        "reprocess_requested",
        f"previous_run={previous_run_number}; previous_status={previous_status}; corrections={len(document.corrections)}",
    )
    db.commit()
    document = process_document_record(
        db, document_id, document_type=document_type, ocr_engine=ocr_engine
    )
    document = load_document(db, document_id)
    new_failed = document.processing_status == "failed" or document.status == "failed"
    if previous_status in {"validated", "rejected"} and not new_failed:
        document.status = previous_status
        document.validated_at = previous_validated_at
        document.updated_at = utcnow()
        _log(
            db,
            document.id,
            "reprocess_preserved_human_decision",
            f"status={previous_status}; validated_at={previous_validated_at}",
        )
    current = latest_result(document)
    _log(
        db,
        document.id,
        "reprocess_completed",
        (
            f"previous_run={previous_run_number}; new_run={current.run_number if current else None}; "
            f"corrections_kept={len(document.corrections)}"
        ),
    )
    db.commit()
    return load_document(db, document_id)


def process_document_record(
    db: Session,
    document_id: UUID,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> Document:
    document = load_document(db, document_id)
    if document.status == "processing":
        raise ConflictError("Ce document est déjà en cours de traitement.")
    path = read_original(document.storage_path)
    document.status = "processing"
    document.processing_status = "processing"
    document.updated_at = utcnow()
    _log(db, document.id, "processing_started", str(path.name))
    db.commit()

    try:
        pipeline_result = run_pipeline(str(path), document_type=document_type, ocr_engine=ocr_engine)
    except Exception as exc:
        logger.exception("pipeline_failed")
        document = load_document(db, document_id)
        document.status = "failed"
        document.processing_status = "failed"
        document.error_message = str(exc)
        document.processed_at = utcnow()
        document.updated_at = utcnow()
        _log(db, document.id, "processing_failed", str(exc))
        db.commit()
        return load_document(db, document_id)

    document = load_document(db, document_id)
    result = _persist_pipeline_result(db, document, pipeline_result)
    db.commit()
    try:
        from app.services.mongo_store import store_pipeline_result

        store_pipeline_result(
            document_id=str(document.id),
            run_number=result.run_number,
            filename=document.original_filename,
            pipeline_result=pipeline_result,
        )
    except Exception:
        logger.exception("mongo_store_after_pipeline_failed")
    from app.services.workflows import run_document_workflows

    run_document_workflows(db, document_id)
    return load_document(db, document_id)


def update_workflow_status(
    db: Session,
    document_id: UUID,
    status: str,
    comment: str | None = None,
) -> Document:
    if status not in HUMAN_DECISIONS:
        raise AppError(
            "Seules les décisions humaines pending_review, validated ou rejected sont acceptées.",
            status_code=400,
            code="invalid_status",
        )
    document = load_document(db, document_id)
    if document.status in {"uploaded", "processing"}:
        raise ConflictError("Le document doit d'abord être traité avant une décision humaine.")
    if status == "validated" and document.status == "failed" and not document.results:
        raise ConflictError("Un document en échec sans résultat ne peut pas être validé.")
    document.status = status
    document.updated_at = utcnow()
    document.validated_at = utcnow() if status == "validated" else None
    detail = comment or f"Décision humaine : {status}"
    _log(db, document.id, "human_review", detail)
    db.commit()
    from app.services.workflows import notify, run_document_workflows

    notify(
        db,
        document_id=document.id,
        kind="human_review",
        title=f"Decision humaine {status}",
        detail=detail,
    )
    db.commit()
    run_document_workflows(db, document_id)
    logger.info("human_review", extra={"document_id": str(document.id), "status": status})
    return load_document(db, document_id)


def original_file(db: Session, document_id: UUID):
    document = get_document(db, document_id)
    return document, read_original(document.storage_path)


def delete_document(db: Session, document_id: UUID, confirm: bool, delete_original_file: bool) -> None:
    if not confirm:
        raise ForbiddenError(
            "La suppression exige confirm=true. Le fichier original n'est pas effacé sans autorisation."
        )
    document = load_document(db, document_id)
    document.deleted_at = datetime.now(timezone.utc)
    document.updated_at = utcnow()
    _log(db, document.id, "deleted", "suppression logique")
    if delete_original_file:
        delete_original(document.storage_path)
        _log(db, document.id, "original_deleted", document.storage_path)
    db.commit()
    logger.info(
        "document_deleted",
        extra={"document_id": str(document.id), "original_deleted": delete_original_file},
    )


def recover_interrupted_processing(db: Session) -> int:
    """Mark documents left in processing after a crash so they can be retried."""
    stmt = select(Document).where(
        Document.deleted_at.is_(None),
        Document.status == "processing",
    )
    recovered = 0
    for document in db.scalars(stmt):
        document.status = "failed"
        document.processing_status = "failed"
        document.error_message = (
            "Traitement interrompu : le processus backend s'est arrêté pendant l'OCR ou le LLM. "
            "Relancer POST /api/documents/{id}/process."
        )
        document.processed_at = utcnow()
        document.updated_at = utcnow()
        _log(db, document.id, "processing_interrupted", document.error_message)
        recovered += 1
    if recovered:
        db.commit()
        logger.info("recovered_interrupted_processing", extra={"count": recovered})
    return recovered


def count_documents(db: Session) -> int:
    return int(db.scalar(select(func.count()).select_from(Document).where(Document.deleted_at.is_(None))) or 0)
