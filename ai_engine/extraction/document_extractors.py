"""Contract, form, and administrative extraction. Invoice stays in invoice_extractor.py."""

from __future__ import annotations

from collections.abc import Callable

from ai_engine.cleaning.text_cleaner import clean_ocr_text
from ai_engine.cleaning.validation_service import clean_administrative, clean_contract, clean_form
from ai_engine.config import settings
from ai_engine.extraction.schemas import empty_administrative, empty_contract, empty_form
from ai_engine.llm.llm_service import LLMService
from ai_engine.llm.prompts import (
    ADMINISTRATIVE_SYSTEM_PROMPT,
    CONTRACT_SYSTEM_PROMPT,
    FORM_SYSTEM_PROMPT,
    administrative_user_prompt,
    contract_user_prompt,
    form_user_prompt,
)


def extract_contract_fields(
    ocr_text: str,
    llm: LLMService | None = None,
    grounding_text: str | None = None,
) -> tuple[dict, str | None, list[str]]:
    return _run(
        ocr_text, CONTRACT_SYSTEM_PROMPT, contract_user_prompt, clean_contract, empty_contract, llm, grounding_text
    )


def extract_form_fields(
    ocr_text: str,
    llm: LLMService | None = None,
    grounding_text: str | None = None,
) -> tuple[dict, str | None, list[str]]:
    return _run(ocr_text, FORM_SYSTEM_PROMPT, form_user_prompt, clean_form, empty_form, llm, grounding_text)


def extract_administrative_fields(
    ocr_text: str,
    llm: LLMService | None = None,
    grounding_text: str | None = None,
) -> tuple[dict, str | None, list[str]]:
    return _run(
        ocr_text,
        ADMINISTRATIVE_SYSTEM_PROMPT,
        administrative_user_prompt,
        clean_administrative,
        empty_administrative,
        llm,
        grounding_text,
    )


def _run(
    ocr_text: str,
    system_prompt: str,
    user_prompt: Callable[[str], str],
    cleaner: Callable[[dict | None, str], tuple[dict, list[str]]],
    empty: Callable[[], dict],
    llm: LLMService | None,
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
    parsed, raw, llm_errors = service.complete_json(system_prompt, user_prompt(prompt_text))
    errors.extend(llm_errors)
    if parsed is None:
        return empty(), raw, errors
    data, grounding_errors = cleaner(parsed, ground_source)
    errors.extend(grounding_errors)
    return data, raw, errors
