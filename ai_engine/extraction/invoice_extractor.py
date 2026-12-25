"""Extract invoice fields with the local model, then keep only OCR-supported values."""

from __future__ import annotations

from ai_engine.cleaning.text_cleaner import clean_ocr_text
from ai_engine.cleaning.validation_service import clean_invoice
from ai_engine.config import settings
from ai_engine.extraction.schemas import empty_invoice
from ai_engine.llm.llm_service import LLMService
from ai_engine.llm.prompts import INVOICE_SYSTEM_PROMPT, invoice_user_prompt


def extract_invoice_fields(
    ocr_text: str,
    llm: LLMService | None = None,
    grounding_text: str | None = None,
) -> tuple[dict, str | None, list[str]]:
    service = llm or LLMService()
    prompt_source = clean_ocr_text(ocr_text)
    ground_source = clean_ocr_text(grounding_text if grounding_text is not None else ocr_text)
    errors: list[str] = []
    prompt_text = prompt_source
    if len(prompt_text) > settings.llm_max_chars:
        prompt_text = prompt_text[: settings.llm_max_chars]
        errors.append(
            "OCR text was truncated before the LLM call. extracted_text still contains the full OCR text."
        )
    parsed, raw, llm_errors = service.complete_json(INVOICE_SYSTEM_PROMPT, invoice_user_prompt(prompt_text))
    errors.extend(llm_errors)
    if parsed is None:
        return empty_invoice(), raw, errors
    data, grounding_errors = clean_invoice(parsed, ground_source)
    errors.extend(grounding_errors)
    return data, raw, errors
