"""Derive missing fields from the real pipeline payload. Nothing is filled in."""

from __future__ import annotations

import sys
from typing import Any

from app.config import settings
from app.constants import OFFICIAL_CATEGORIES


def _fields_by_type() -> dict[str, tuple[str, ...]]:
    root = str(settings.ai_project_root)
    if root not in sys.path:
        sys.path.insert(0, root)
    from ai_engine.extraction.schemas import FIELDS_BY_TYPE

    return FIELDS_BY_TYPE


def compute_missing_fields(document_type: str | None, extracted_data: dict[str, Any] | None) -> list[str]:
    if document_type not in OFFICIAL_CATEGORIES:
        return []
    fields = _fields_by_type().get(document_type, ())
    data = extracted_data or {}
    missing: list[str] = []
    for name in fields:
        value = data.get(name)
        if value is None or value == "" or value == []:
            missing.append(name)
    return missing


def decide_workflow_status(pipeline_result: dict[str, Any]) -> str:
    """Map a real pipeline result to a workflow status. Never returns validated."""
    processing_status = pipeline_result.get("processing_status")
    document_type = pipeline_result.get("document_type")
    if processing_status == "failed":
        return "failed"
    if document_type not in OFFICIAL_CATEGORIES:
        return "pending_review"
    missing = compute_missing_fields(document_type, pipeline_result.get("extracted_data") or {})
    errors = pipeline_result.get("errors") or []
    if missing or errors:
        return "pending_review"
    return "processed"
