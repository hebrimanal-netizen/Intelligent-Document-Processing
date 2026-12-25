"""Workflow, archive, signalling and notification endpoints."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security.deps import get_current_user, require_admin
from app.services import documents as document_service
from app.services import workflows as workflow_service

router = APIRouter(tags=["workflows"], dependencies=[Depends(get_current_user)])


@router.get("/api/workflows/summary", summary="Resume des workflows executes")
def get_workflow_summary(db: Session = Depends(get_db)) -> dict:
    return workflow_service.workflow_summary(db)


@router.get("/api/notifications", summary="Notifications et historique de signalement")
def get_notifications(
    include_acknowledged: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> dict:
    items = workflow_service.list_notifications(db, include_acknowledged=include_acknowledged)
    return {"items": items, "total": len(items)}


@router.post("/api/notifications/{notification_id}/ack", summary="Accuser reception d'une notification")
def ack_notification(notification_id: UUID, db: Session = Depends(get_db)) -> dict:
    return workflow_service.acknowledge_notification(db, notification_id)


@router.get("/api/documents/{document_id}/workflow", summary="Historique workflow d'un document")
def get_document_workflow(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document_service.load_document(db, document_id)
    return workflow_service.workflow_history(db, document_id)


@router.post("/api/documents/{document_id}/workflow/run", summary="Executer validation, classement, archivage, signalement")
def run_document_workflow(document_id: UUID, db: Session = Depends(get_db)) -> dict:
    document_service.load_document(db, document_id)
    return workflow_service.run_document_workflows(db, document_id)


@router.post("/api/workflows/run-processed", summary="Executer les workflows sur les documents deja traites")
def run_processed_workflows(db: Session = Depends(get_db), _admin: User = Depends(require_admin)) -> dict:
    executed = []
    for document in document_service.list_documents(db):
        if document.processed_at is None:
            continue
        executed.append(workflow_service.run_document_workflows(db, document.id))
    return {"executed": True, "count": len(executed), "items": executed}
