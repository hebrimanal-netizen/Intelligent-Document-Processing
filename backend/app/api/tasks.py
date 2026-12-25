"""Celery task status endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.security.deps import get_current_user
from app.services.async_jobs import celery_status, task_status

router = APIRouter(tags=["tasks"], dependencies=[Depends(get_current_user)])


@router.get("/api/tasks/status", summary="État Redis et workers Celery")
def get_async_status() -> dict:
    return celery_status()


@router.get("/api/tasks/{task_id}", summary="Suivi d'une tâche Celery")
def get_task(task_id: str) -> dict:
    return task_status(task_id)
