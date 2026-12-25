"""Persist human field corrections without overwriting the original extraction."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.exceptions import AppError, ConflictError
from app.models import FieldCorrection, utcnow
from app.services.documents import _log, latest_result, load_document
from app.services.fields import compute_missing_fields


def latest_corrections_by_field(document) -> dict[str, FieldCorrection]:
    latest: dict[str, FieldCorrection] = {}
    for item in sorted(document.corrections, key=lambda row: row.created_at):
        latest[item.field_name] = item
    return latest


def original_extracted_data(document) -> dict[str, Any]:
    result = latest_result(document)
    if result is None:
        return {}
    if isinstance(result.extracted_data, dict):
        return dict(result.extracted_data)
    payload = result.pipeline_payload or {}
    data = payload.get("extracted_data")
    return dict(data) if isinstance(data, dict) else {}


def current_extracted_data(document) -> dict[str, Any]:
    data = original_extracted_data(document)
    for name, correction in latest_corrections_by_field(document).items():
        data[name] = correction.corrected_value
    return data


def serialize_corrections(document) -> list[dict[str, Any]]:
    rows = sorted(document.corrections, key=lambda row: row.created_at)
    return [
        {
            "id": str(item.id),
            "field_name": item.field_name,
            "original_value": item.original_value,
            "corrected_value": item.corrected_value,
            "comment": item.comment,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in rows
    ]


def apply_field_corrections(
    db: Session,
    document_id: UUID,
    fields: list[dict[str, Any]],
    comment: str | None = None,
):
    document = load_document(db, document_id)
    if document.status in {"uploaded", "processing"}:
        raise ConflictError("Le document doit d'abord être traité avant une correction humaine.")
    result = latest_result(document)
    if result is None:
        raise ConflictError("Aucun résultat d'extraction n'est enregistré pour ce document.")

    original = original_extracted_data(document)
    current = current_extracted_data(document)
    allowed = set(original.keys()) | {field.field_name for field in result.fields}
    if not allowed and document.document_type in {None, "unknown"}:
        raise AppError(
            "Un refus de classification n'a pas de champs structurés à corriger.",
            status_code=400,
            code="no_schema",
        )

    saved = 0
    for item in fields:
        name = str(item.get("field_name") or "").strip()
        if not name:
            raise AppError("Le nom du champ est obligatoire.", status_code=400, code="invalid_field")
        if allowed and name not in allowed:
            raise AppError(
                f"Le champ {name} n'appartient pas au schéma extrait.",
                status_code=400,
                code="unknown_field",
            )
        corrected = item.get("corrected_value")
        previous = current.get(name, original.get(name))
        if previous == corrected:
            continue
        db.add(
            FieldCorrection(
                document_id=document.id,
                result_id=result.id,
                field_name=name,
                original_value=original.get(name),
                corrected_value=corrected,
                comment=item.get("comment") or comment,
            )
        )
        current[name] = corrected
        saved += 1
        for extracted in result.fields:
            if extracted.field_name == name:
                extracted.field_value = corrected
                extracted.is_missing = corrected is None or corrected == "" or corrected == []

    if saved == 0:
        raise AppError(
            "Aucune correction n'a été enregistrée : les valeurs sont identiques.",
            status_code=400,
            code="no_change",
        )

    missing = compute_missing_fields(document.document_type, current)
    result.missing_fields = missing
    document.updated_at = utcnow()
    if document.status == "validated":
        document.status = "pending_review"
        document.validated_at = None
    elif document.status not in {"failed", "rejected"}:
        document.status = "pending_review" if missing else document.status
        if document.status == "processed" and missing:
            document.status = "pending_review"
    detail = comment or f"{saved} champ(s) corrigé(s)"
    _log(db, document.id, "human_correction", detail)
    db.commit()
    return load_document(db, document_id)
