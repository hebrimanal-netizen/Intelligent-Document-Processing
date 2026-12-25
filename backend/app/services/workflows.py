"""Execute IDP workflows in FastAPI: validate, file, archive, signal, notify.

n8n and Celery are not required. Each function writes a real log or file.
Missing extracted fields stay null. Nothing is invented.
"""

from __future__ import annotations

import json
import logging
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.constants import OFFICIAL_CATEGORIES
from app.models import Document, Notification, ProcessingLog, utcnow
from app.services.documents import latest_result, load_document
from app.services.fields import compute_missing_fields

logger = logging.getLogger(__name__)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$|^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}$")
ARCHIVE_MIN_FREE_BYTES = 400 * 1024 * 1024


def _log(db: Session, document_id: UUID, event: str, detail: str | None = None) -> None:
    db.add(ProcessingLog(document_id=document_id, event=event, detail=detail))


def notify(
    db: Session,
    *,
    document_id: UUID | None,
    kind: str,
    title: str,
    detail: str | None = None,
) -> Notification:
    item = Notification(
        document_id=document_id,
        kind=kind,
        title=title,
        detail=detail,
        acknowledged=False,
    )
    db.add(item)
    db.flush()
    return item


def _as_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip().replace(" ", "").replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def validate_extracted_fields(document_type: str | None, extracted_data: dict[str, Any] | None) -> dict[str, Any]:
    """Automatic field validation. Absent values stay missing; they are not filled."""
    data = extracted_data or {}
    missing = compute_missing_fields(document_type, data)
    inconsistencies: list[str] = []
    checked: list[str] = []

    if document_type == "invoice":
        checked.extend(
            [
                "invoice_date",
                "due_date",
                "total_before_tax",
                "tax_amount",
                "total_including_tax",
                "currency",
            ]
        )
        for field in ("invoice_date", "due_date"):
            value = data.get(field)
            if isinstance(value, str) and value.strip() and not DATE_RE.match(value.strip()):
                inconsistencies.append(f"{field} n'a pas un format de date reconnu: {value}")
        invoice_date = data.get("invoice_date")
        due_date = data.get("due_date")
        if (
            isinstance(invoice_date, str)
            and isinstance(due_date, str)
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}", invoice_date.strip())
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}", due_date.strip())
            and due_date.strip() < invoice_date.strip()
        ):
            inconsistencies.append("due_date est anterieure a invoice_date.")
        before = _as_number(data.get("total_before_tax"))
        tax = _as_number(data.get("tax_amount"))
        total = _as_number(data.get("total_including_tax"))
        if before is not None and tax is not None and total is not None:
            expected = before + tax
            if abs(expected - total) > 0.05:
                inconsistencies.append(
                    f"total_including_tax={total} ne correspond pas a total_before_tax+tax_amount={expected}."
                )
        currency = data.get("currency")
        if isinstance(currency, str) and currency.strip() and len(currency.strip()) not in {3, 1}:
            if currency.strip().upper() not in {"EUR", "USD", "MAD", "GBP", "DH"}:
                inconsistencies.append(f"currency inattendue: {currency}")
    elif document_type == "contract":
        checked.extend(["start_date", "end_date", "parties"])
        start = data.get("start_date")
        end = data.get("end_date")
        if isinstance(start, str) and start.strip() and not DATE_RE.match(start.strip()):
            inconsistencies.append(f"start_date n'a pas un format de date reconnu: {start}")
        if isinstance(end, str) and end.strip() and not DATE_RE.match(end.strip()):
            inconsistencies.append(f"end_date n'a pas un format de date reconnu: {end}")
        parties = data.get("parties")
        if parties is not None and not isinstance(parties, list):
            inconsistencies.append("parties doit etre une liste ou null.")
    elif document_type == "form":
        checked.extend(["field_names", "field_values"])
        names = data.get("field_names")
        values = data.get("field_values")
        if names is None and values is None:
            pass
        elif not isinstance(names, list) or not isinstance(values, list):
            inconsistencies.append("field_names et field_values doivent etre des listes alignees ou null.")
        elif len(names) != len(values):
            inconsistencies.append("field_names et field_values n'ont pas la meme longueur.")
    elif document_type == "administrative":
        checked.extend(["date", "reference"])
        value = data.get("date")
        if isinstance(value, str) and value.strip() and not DATE_RE.match(value.strip()):
            inconsistencies.append(f"date n'a pas un format de date reconnu: {value}")
    elif document_type not in OFFICIAL_CATEGORIES:
        inconsistencies.append("Classification refusee ou absente: aucun schema metier n'est valide.")

    status = "ok"
    if missing or inconsistencies:
        status = "needs_review"
    if document_type not in OFFICIAL_CATEGORIES:
        status = "refused"
    return {
        "status": status,
        "document_type": document_type,
        "missing_fields": missing,
        "inconsistencies": inconsistencies,
        "checked_fields": checked,
        "absent_fields_remain_null": True,
        "duplicates": [],
    }


def _disk_free(path: Path) -> int | None:
    try:
        usage = shutil.disk_usage(path if path.exists() else path.anchor or path)
        return int(usage.free)
    except OSError:
        return None


def archive_search_roots() -> list[Path]:
    roots: list[Path] = []
    for candidate in (Path(r"D:\IDP-Backup\archive"), settings.storage_dir / "archive"):
        if candidate.drive.upper() == "F:":
            continue
        roots.append(candidate)
    return roots


def archive_root() -> Path:
    preferred = Path(r"D:\IDP-Backup\archive")
    fallback = settings.storage_dir / "archive"
    for candidate in (preferred, fallback):
        drive = candidate.drive.upper()
        if drive == "F:":
            continue
        free = _disk_free(candidate)
        if free is None:
            continue
        if free < ARCHIVE_MIN_FREE_BYTES:
            logger.warning("archive_disk_low", extra={"path": str(candidate), "free_bytes": free})
            continue
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            probe = candidate / ".idp_write_probe"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return candidate
        except OSError:
            continue
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def document_archive_manifest(document: Document) -> Path | None:
    doc_id = str(document.id)
    for root in archive_search_roots():
        if not root.is_dir():
            continue
        matches = list(root.glob(f"*/{doc_id}/archive.json"))
        if matches:
            return matches[0]
    return None


def file_document(document: Document) -> str:
    category = document.document_type if document.document_type in OFFICIAL_CATEGORIES else "unknown"
    return category


def archive_document(db: Session, document: Document) -> dict[str, Any]:
    category = file_document(document)
    root = archive_root()
    folder = root / category / str(document.id)
    folder.mkdir(parents=True, exist_ok=True)
    source = Path(document.storage_path)
    copied = None
    if source.is_file():
        destination = folder / document.original_filename
        if not destination.exists() or destination.stat().st_size != source.stat().st_size:
            shutil.copy2(source, destination)
        copied = str(destination)
    result = latest_result(document)
    payload = {
        "document_id": str(document.id),
        "source_name": document.original_filename,
        "category": category,
        "workflow_status": document.status,
        "processing_status": document.processing_status,
        "archived_at": utcnow().isoformat(),
        "original_copy": copied,
        "extracted_data": result.extracted_data if result is not None else None,
        "classification": result.classification if result is not None else None,
    }
    manifest = folder / "archive.json"
    manifest.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    _log(db, document.id, "archived", f"{category} -> {folder}")
    return {
        "archive_dir": str(folder),
        "manifest": str(manifest),
        "original_copy": copied,
        "category": category,
        "root": str(root),
    }


def run_document_workflows(db: Session, document_id: UUID) -> dict[str, Any]:
    """Run validation, filing, archive, signalling and notification for one document."""
    document = load_document(db, document_id)
    result = latest_result(document)
    extracted = {}
    if result is not None and isinstance(result.extracted_data, dict):
        extracted = dict(result.extracted_data)
        latest_by_field = {}
        for item in sorted(document.corrections, key=lambda row: row.created_at):
            latest_by_field[item.field_name] = item
        for name, correction in latest_by_field.items():
            extracted[name] = correction.corrected_value

    validation = validate_extracted_fields(document.document_type, extracted)
    from app.services.documents import find_duplicates

    duplicates = find_duplicates(db, document)
    if duplicates["same_file"]:
        validation["inconsistencies"].append(
            "Doublon de fichier: " + ", ".join(item["filename"] for item in duplicates["same_file"])
        )
    if duplicates["same_invoice_number"]:
        validation["inconsistencies"].append(
            "Doublon de numero de facture: "
            + ", ".join(item["filename"] for item in duplicates["same_invoice_number"])
        )
    if duplicates["is_duplicate"] and validation["status"] == "ok":
        validation["status"] = "needs_review"
    validation["duplicates"] = duplicates
    _log(
        db,
        document.id,
        "auto_validation",
        json.dumps(
            {
                "status": validation["status"],
                "missing": validation["missing_fields"],
                "inconsistencies": validation["inconsistencies"],
                "duplicates": duplicates,
            },
            ensure_ascii=False,
        ),
    )

    filed = file_document(document)
    _log(db, document.id, "classified_filed", f"category={filed}")

    archive = archive_document(db, document)

    signals: list[str] = []
    if document.processing_status == "failed" or document.status == "failed":
        signals.append("processing_failed")
    if document.classification_refused or document.document_type == "unknown":
        signals.append("classification_refused")
    if validation["missing_fields"]:
        signals.append("missing_fields")
    if validation["inconsistencies"]:
        signals.append("inconsistencies")
    if duplicates.get("is_duplicate"):
        signals.append("duplicate")
    if document.status == "pending_review":
        signals.append("pending_review")

    if signals:
        _log(db, document.id, "signaled", ",".join(signals))
        notify(
            db,
            document_id=document.id,
            kind="signal",
            title=f"Signalement {document.original_filename}",
            detail="; ".join(signals),
        )
    else:
        notify(
            db,
            document_id=document.id,
            kind="workflow",
            title=f"Workflow termine {document.original_filename}",
            detail=f"category={filed}; validation={validation['status']}",
        )

    if validation["status"] != "ok" and document.status not in {"validated", "rejected", "failed"}:
        document.status = "pending_review"
        document.updated_at = utcnow()

    db.commit()
    document = load_document(db, document_id)
    return {
        "document_id": str(document.id),
        "executed": True,
        "validation": validation,
        "filed_category": filed,
        "archive": archive,
        "signals": signals,
        "workflow_status": document.status,
        "history": [
            {
                "event": item.event,
                "detail": item.detail,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in sorted(document.logs, key=lambda row: row.created_at)
        ],
    }


def workflow_history(db: Session, document_id: UUID) -> dict[str, Any]:
    document = load_document(db, document_id)
    return {
        "document_id": str(document.id),
        "workflow_status": document.status,
        "document_type": document.document_type,
        "human_corrections": [
            {
                "field_name": item.field_name,
                "original_value": item.original_value,
                "corrected_value": item.corrected_value,
                "comment": item.comment,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in sorted(document.corrections, key=lambda row: row.created_at)
        ],
        "history": [
            {
                "event": item.event,
                "detail": item.detail,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in sorted(document.logs, key=lambda row: row.created_at)
        ],
    }


def list_notifications(db: Session, include_acknowledged: bool = False) -> list[dict[str, Any]]:
    stmt = select(Notification).order_by(Notification.created_at.desc())
    if not include_acknowledged:
        stmt = stmt.where(Notification.acknowledged.is_(False))
    items = []
    for item in db.scalars(stmt):
        items.append(
            {
                "id": str(item.id),
                "document_id": str(item.document_id) if item.document_id else None,
                "kind": item.kind,
                "title": item.title,
                "detail": item.detail,
                "acknowledged": item.acknowledged,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
        )
    return items


def acknowledge_notification(db: Session, notification_id: UUID) -> dict[str, Any]:
    item = db.get(Notification, notification_id)
    if item is None:
        from app.exceptions import NotFoundError

        raise NotFoundError("Notification introuvable.")
    item.acknowledged = True
    db.commit()
    return {
        "id": str(item.id),
        "acknowledged": True,
        "kind": item.kind,
        "title": item.title,
    }


def _n8n_available() -> bool:
    try:
        import httpx

        response = httpx.get("http://127.0.0.1:5678/healthz", timeout=1.5)
        return response.status_code < 500
    except Exception:
        return False


def _celery_available() -> bool:
    try:
        from app.services.async_jobs import celery_status

        status = celery_status()
        return bool(status.get("celery"))
    except Exception:
        return False


def workflow_summary(db: Session) -> dict[str, Any]:
    documents = list(db.scalars(select(Document).where(Document.deleted_at.is_(None))))
    by_category = {key: 0 for key in (*OFFICIAL_CATEGORIES, "unknown")}
    archived = 0
    signaled = 0
    validated = 0
    pending = 0
    write_root = archive_root()
    stored_roots = [root for root in archive_search_roots() if root.is_dir() and any(root.glob("*/*/archive.json"))]
    display_root = stored_roots[0] if stored_roots else write_root
    for document in documents:
        category = document.document_type if document.document_type in OFFICIAL_CATEGORIES else "unknown"
        by_category[category] = by_category.get(category, 0) + 1
        if document.status == "validated":
            validated += 1
        if document.status == "pending_review":
            pending += 1
        if document_archive_manifest(document) is not None:
            archived += 1
        if any(log.event == "signaled" for log in document.logs):
            signaled += 1
    unread = len(list_notifications(db, include_acknowledged=False))
    return {
        "executed_in": "fastapi",
        "n8n": _n8n_available(),
        "celery": _celery_available(),
        "by_category": by_category,
        "archived": archived,
        "signaled": signaled,
        "validated": validated,
        "pending_review": pending,
        "unread_notifications": unread,
        "archive_root": str(display_root),
        "archive_write_root": str(write_root),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
