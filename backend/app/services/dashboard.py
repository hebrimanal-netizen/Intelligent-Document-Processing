"""Dashboard statistics computed from PostgreSQL, never from simulated values."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.constants import OFFICIAL_CATEGORIES, PENDING_WORKFLOW, WORKFLOW_STATUSES
from app.models import Document, ProcessingResult


def dashboard_stats(db: Session) -> dict:
    documents = list(
        db.scalars(select(Document).where(Document.deleted_at.is_(None))).all()
    )
    workflow = {status: 0 for status in WORKFLOW_STATUSES}
    official = {category: 0 for category in OFFICIAL_CATEGORIES}
    unknown_refusals = 0
    failed = 0
    treated = 0
    pending = 0
    error_documents = 0
    error_messages = 0

    evolution_map: dict[str, dict[str, int]] = defaultdict(
        lambda: {"uploaded": 0, "processed": 0, "failed": 0, "validated": 0, "rejected": 0}
    )

    for document in documents:
        workflow[document.status] = workflow.get(document.status, 0) + 1
        if document.status in PENDING_WORKFLOW:
            pending += 1
        if document.processed_at is not None:
            treated += 1
        if document.status == "failed" or document.processing_status == "failed":
            failed += 1
        if document.document_type in OFFICIAL_CATEGORIES:
            official[document.document_type] += 1
        elif document.document_type == "unknown" or document.classification_refused:
            unknown_refusals += 1
        if document.error_message:
            error_documents += 1
            error_messages += len([part for part in document.error_message.split(";") if part.strip()])

        day = _day(document.created_at)
        evolution_map[day]["uploaded"] += 1
        if document.processed_at is not None:
            processed_day = _day(document.processed_at)
            if document.status == "failed" or document.processing_status == "failed":
                evolution_map[processed_day]["failed"] += 1
            else:
                evolution_map[processed_day]["processed"] += 1
        if document.status == "validated":
            evolution_map[_day(document.validated_at or document.updated_at)]["validated"] += 1
        if document.status == "rejected":
            evolution_map[_day(document.updated_at)]["rejected"] += 1

    result_errors = db.scalar(
        select(func.count())
        .select_from(ProcessingResult)
        .join(Document, Document.id == ProcessingResult.document_id)
        .where(Document.deleted_at.is_(None), ProcessingResult.processing_status == "failed")
    ) or 0

    total = len(documents)
    validated = workflow.get("validated", 0)
    rejected = workflow.get("rejected", 0)
    flagged = failed + unknown_refusals + rejected

    evolution = [
        {"date": day, **counts}
        for day, counts in sorted(evolution_map.items())
    ]

    return {
        "total": total,
        "total_documents": total,
        "processed": treated,
        "processed_count": treated,
        "treated": treated,
        "pending": pending,
        "pending_count": pending,
        "queued": workflow.get("uploaded", 0) + workflow.get("processing", 0),
        "validated": validated,
        "validated_count": validated,
        "rejected": rejected,
        "rejected_count": rejected,
        "failed": failed,
        "flagged": flagged,
        "by_category": {
            **official,
            "unknown": unknown_refusals,
        },
        "official_categories": official,
        "unknown_refusals": unknown_refusals,
        "evolution": evolution,
        "errors": {
            "failed_documents": failed,
            "documents_with_errors": error_documents,
            "error_messages": error_messages,
            "failed_results": int(result_errors),
        },
        "workflow": workflow,
    }


def _day(value: datetime | None) -> str:
    if value is None:
        return "unknown"
    return value.date().isoformat()
