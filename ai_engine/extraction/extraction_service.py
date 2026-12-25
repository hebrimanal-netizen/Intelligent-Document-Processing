"""Dispatch extraction to the schema selected by the caller or by the local model."""

from __future__ import annotations

from ai_engine.extraction.document_extractors import (
    extract_administrative_fields,
    extract_contract_fields,
    extract_form_fields,
)
from ai_engine.extraction.invoice_extractor import extract_invoice_fields
from ai_engine.llm.llm_service import LLMService


def extract_invoice(ocr_text: str, llm: LLMService | None = None) -> tuple[dict, str | None, list[str]]:
    return extract_invoice_fields(ocr_text, llm)


def extract_document(
    document_type: str,
    ocr_text: str,
    llm: LLMService | None = None,
    grounding_text: str | None = None,
) -> tuple[dict, str | None, list[str]]:
    if document_type == "invoice":
        return extract_invoice_fields(ocr_text, llm, grounding_text)
    if document_type == "contract":
        return extract_contract_fields(ocr_text, llm, grounding_text)
    if document_type == "form":
        return extract_form_fields(ocr_text, llm, grounding_text)
    if document_type == "administrative":
        return extract_administrative_fields(ocr_text, llm, grounding_text)
    return {}, None, ["document_type is unknown. No schema was extracted."]
