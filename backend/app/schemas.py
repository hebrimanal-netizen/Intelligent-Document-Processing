"""Pydantic request and response models."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.constants import HUMAN_DECISIONS, WORKFLOW_STATUSES


class ErrorResponse(BaseModel):
    detail: str
    code: str | None = None


class StatusUpdateRequest(BaseModel):
    status: Literal["validated", "rejected", "pending_review"]
    comment: str | None = Field(default=None, max_length=2000)


class ProcessRequest(BaseModel):
    wait: bool = True
    document_type: str | None = None
    ocr_engine: str | None = None


class ReprocessRequest(BaseModel):
    confirm: bool = False
    wait: bool = True
    document_type: str | None = None
    ocr_engine: str | None = None


class FieldCorrectionItem(BaseModel):
    field_name: str = Field(min_length=1, max_length=64)
    corrected_value: Any = None
    comment: str | None = Field(default=None, max_length=2000)


class FieldCorrectionRequest(BaseModel):
    fields: list[FieldCorrectionItem] = Field(min_length=1)
    comment: str | None = Field(default=None, max_length=2000)


class FieldCorrectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    field_name: str
    original_value: Any = None
    corrected_value: Any = None
    comment: str | None = None
    created_at: datetime


class ExtractedFieldOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    field_name: str
    field_value: Any = None
    original_value: Any = None
    corrected_value: Any = None
    is_missing: bool
    evidence: str | None = None
    corrected: bool = False


class ProcessingLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event: str
    detail: str | None = None
    created_at: datetime


class DocumentSummary(BaseModel):
    id: str
    document_id: str
    source_name: str
    filename: str
    mime_type: str
    content_type: str
    size_bytes: int
    document_type: str | None = None
    category: str | None = None
    processing_status: str | None = None
    workflow_status: str
    status: str
    classification_refused: bool = False
    missing_fields: list[str] = Field(default_factory=list)
    created_at: datetime
    uploaded_at: datetime
    processed_at: datetime | None = None
    validated_at: datetime | None = None
    result: dict[str, Any] | None = None
    extracted_data: dict[str, Any] | None = None
    extracted_data_original: dict[str, Any] | None = None


class DocumentDetail(DocumentSummary):
    sha256: str
    error_message: str | None = None
    missing_fields: list[str] = Field(default_factory=list)
    extracted_fields: list[ExtractedFieldOut] = Field(default_factory=list)
    corrections: list[FieldCorrectionOut] = Field(default_factory=list)
    logs: list[ProcessingLogOut] = Field(default_factory=list)
    duplicates: dict[str, Any] = Field(default_factory=dict)


class DocumentListResponse(BaseModel):
    items: list[DocumentSummary]
    documents: list[DocumentSummary]
    total: int


class DashboardStats(BaseModel):
    total: int
    total_documents: int
    processed: int
    processed_count: int
    pending: int
    pending_count: int
    validated: int
    validated_count: int
    rejected: int
    rejected_count: int
    failed: int
    flagged: int
    by_category: dict[str, int]
    official_categories: dict[str, int]
    unknown_refusals: int
    evolution: list[dict[str, Any]]
    errors: dict[str, Any]
    workflow: dict[str, int]


class HealthResponse(BaseModel):
    status: str
    database: str
    ollama: str
    pipeline: str
    storage: str
    ollama_model: str
    details: dict[str, Any] = Field(default_factory=dict)


def ensure_workflow_status(value: str) -> str:
    if value not in WORKFLOW_STATUSES:
        raise ValueError(f"Statut inconnu: {value}")
    return value


def ensure_human_decision(value: str) -> str:
    if value not in HUMAN_DECISIONS:
        raise ValueError(f"Décision humaine invalide: {value}")
    return value
