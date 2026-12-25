"""Celery application for long IDP pipeline jobs. Redis is the broker."""

from __future__ import annotations

import os

from celery import Celery

BROKER = os.getenv("IDP_CELERY_BROKER", "redis://127.0.0.1:6379/0")
BACKEND = os.getenv("IDP_CELERY_BACKEND", "redis://127.0.0.1:6379/1")

celery_app = Celery("idp", broker=BROKER, backend=BACKEND, include=["app.tasks"])
celery_app.conf.update(
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    broker_connection_retry_on_startup=True,
    task_time_limit=1200,
    task_soft_time_limit=1140,
)
