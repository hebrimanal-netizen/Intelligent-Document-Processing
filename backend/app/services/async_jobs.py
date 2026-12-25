"""Enqueue long pipeline jobs on Celery when Redis is reachable."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


def celery_status() -> dict[str, Any]:
    try:
        import redis
        from app.celery_app import BROKER

        client = redis.Redis.from_url(BROKER, socket_connect_timeout=1.5)
        pong = client.ping()
        inspect = None
        workers = []
        try:
            from app.celery_app import celery_app

            inspect = celery_app.control.inspect(timeout=1.0)
            ping = inspect.ping() if inspect is not None else None
            workers = sorted((ping or {}).keys())
        except Exception as exc:
            return {
                "redis": bool(pong),
                "celery": False,
                "workers": [],
                "error": str(exc),
            }
        return {
            "redis": bool(pong),
            "celery": bool(workers),
            "workers": workers,
            "error": None,
        }
    except Exception as exc:
        return {"redis": False, "celery": False, "workers": [], "error": str(exc)}


def enqueue_process(document_id: str, document_type: str | None = None, ocr_engine: str | None = None) -> dict[str, Any]:
    from app.tasks import process_document_task

    async_result = process_document_task.delay(document_id, document_type, ocr_engine)
    return {"queued": True, "task_id": async_result.id, "backend": "celery"}


def enqueue_reprocess(document_id: str, document_type: str | None = None, ocr_engine: str | None = None) -> dict[str, Any]:
    from app.tasks import reprocess_document_task

    async_result = reprocess_document_task.delay(document_id, document_type, ocr_engine)
    return {"queued": True, "task_id": async_result.id, "backend": "celery"}


def task_status(task_id: str) -> dict[str, Any]:
    from app.celery_app import celery_app

    result = celery_app.AsyncResult(task_id)
    payload: dict[str, Any] = {
        "task_id": task_id,
        "state": result.state,
        "ready": result.ready(),
        "successful": result.successful() if result.ready() else False,
    }
    if result.failed():
        payload["error"] = str(result.result)
    elif result.successful():
        payload["result"] = result.result
    elif result.state == "STARTED":
        payload["result"] = result.info
    return payload
