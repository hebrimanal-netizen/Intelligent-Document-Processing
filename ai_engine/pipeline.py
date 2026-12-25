"""Document pipeline: validate, preprocess, OCR, document AI, local LLM, grounded JSON."""

from __future__ import annotations

import gc
import logging
from pathlib import Path

from ai_engine.cleaning.ocr_quality import assess_ocr_quality, fields_to_verify
from ai_engine.config import settings
from ai_engine.document_ai.document_ai_service import analyze_document
from ai_engine.extraction.evidence import build_field_evidence
from ai_engine.extraction.extraction_service import extract_document
from ai_engine.extraction.keywords import YAKE_TARGET, extract_keywords, yake_language
from ai_engine.extraction.schemas import FIELDS_BY_TYPE, empty_extracted_data, normalize_document_type
from ai_engine.llm.chunk_merge import merge_extracted_fields, split_page_texts
from ai_engine.llm.classifier import classify_document
from ai_engine.llm.llm_service import LLMService
from ai_engine.ocr.ocr_service import extract_text
from ai_engine.ocr.paddle_ocr_engine import PaddleOCREngine
from ai_engine.ocr.tesseract_engine import TesseractEngine
from ai_engine.preprocessing.preprocessing_service import prepare_document

logger = logging.getLogger(__name__)

EMPTY_OCR_MESSAGE = (
    "OCR produced no usable text. Extraction was not started. This is not a local-model failure."
)
UNGROUNDED_INVOICE_MESSAGE = (
    "No invoice field was grounded. OCR text was present. Missing fields stay null. "
    "This is not an empty-OCR result."
)
LLM_INVOICE_FAILURE_MESSAGE = (
    "The local model did not return usable invoice JSON. OCR text was present. "
    "Missing fields stay null. This is not an empty-OCR result."
)
EMPTY_EXTRACTION_MESSAGE = (
    "The model returned valid JSON and every field is null. OCR text was present. "
    "Missing fields stay null. This is an empty extraction, not a local-model failure."
)
LLM_FAILURE_MESSAGE = (
    "The local model did not return usable JSON. OCR text was present. "
    "Missing fields stay null. This is a model failure, not an empty extraction."
)


def process_document(
    file_path: str,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> dict:
    """Read one PDF or image and return grounded JSON for the selected schema.

    When document_type is omitted, qwen2.5:1.5b and heading rules decide invoice.
    The 3-class TF-IDF model may then propose contract, form, or administrative.
    invoice is not a trained class of that checkpoint. When ocr_engine is omitted,
    EasyOCR stays selected. paddleocr and tesseract are explicit overrides only.
    """
    source_name = Path(file_path).name
    errors: list[str] = []
    extracted_text = ""
    ocr_payload = _empty_ocr()
    raw_llm_output = None
    classification = _classification_not_run()
    requested, type_error = _parse_requested_type(document_type)
    selected_engine, engine_error = _parse_ocr_engine(ocr_engine)
    active_type = requested if requested is not None else "unknown"
    extracted_data = empty_extracted_data(active_type)
    analysis = None
    if type_error:
        errors.append(type_error)
        return _response(
            document_type="unknown",
            source_name=source_name,
            extracted_text="",
            extracted_data={},
            analysis=_safe_analysis(),
            status="failed",
            errors=errors,
            ocr_payload=ocr_payload,
            raw_llm_output=None,
            classification=classification,
        )
    if engine_error:
        errors.append(engine_error)
        return _response(
            document_type=active_type,
            source_name=source_name,
            extracted_text="",
            extracted_data=empty_extracted_data(active_type),
            analysis=_safe_analysis(),
            status="failed",
            errors=errors,
            ocr_payload=ocr_payload,
            raw_llm_output=None,
            classification=classification,
        )
    prepared = None
    try:
        prepared = prepare_document(file_path)
        errors.extend(prepared.warnings)
        ocr_result = extract_text(prepared, engine_name=selected_engine)
        ocr_payload = ocr_result.to_dict()
        extracted_text = ocr_result.full_text
        errors.extend(ocr_result.errors)
        analysis = analyze_document(pages=prepared.pages, ocr_pages=ocr_result.pages)
        del prepared
        prepared = None
        gc.collect()
        if not extracted_text.strip():
            if EMPTY_OCR_MESSAGE not in errors:
                errors.append(EMPTY_OCR_MESSAGE)
            return _response(
                document_type=active_type,
                source_name=source_name,
                extracted_text="",
                extracted_data=empty_extracted_data(active_type),
                analysis=analysis,
                status="failed",
                errors=errors,
                ocr_payload=ocr_payload,
                raw_llm_output=None,
                classification=classification,
            )
        llm = LLMService()
        if requested is None:
            page_texts = [page.text for page in ocr_result.pages]
            active_type, classification_raw, class_errors, model_label, routing = classify_document(
                extracted_text, llm, page_texts
            )
            errors.extend(class_errors)
            business = (routing or {}).get("business_classifier") or {}
            classification = {
                "source": settings.ollama_model,
                "model": settings.ollama_model,
                "document_type": model_label,
                "raw_llm_output": classification_raw,
                "final_document_type": active_type,
                "displayed_category": active_type,
                "routing": (routing or {}).get("routing"),
                "invoice_trained": False,
                "invoice_is_trained_class": False,
                "business_prediction": business.get("predicted"),
                "business_score": business.get("score"),
                "business_model_version": business.get("model_version"),
                "business_threshold": business.get("threshold"),
                "business_accepted": bool(business.get("used_for_decision")),
                "business_accepted_raw": business.get("accepted_raw"),
                "business_used_for_decision": bool((routing or {}).get("business_used_for_decision")),
                "business_classifier": business,
            }
            raw_llm_output = classification_raw
        else:
            active_type = requested
            classification = {
                "source": "caller",
                "model": None,
                "document_type": active_type,
                "raw_llm_output": None,
                "final_document_type": active_type,
                "displayed_category": active_type,
                "routing": "caller",
                "invoice_trained": False,
                "invoice_is_trained_class": False,
            }
        if active_type == "unknown":
            extracted_data = {}
            extraction_raw = None
            if requested is None and not any(
                "no schema was extracted" in item or "set to unknown" in item for item in errors
            ):
                errors.append("document_type is unknown. No schema was extracted.")
        else:
            extracted_data, extraction_raw, extraction_errors = _extract_by_page(
                active_type, extracted_text, ocr_result.pages, llm
            )
            errors.extend(extraction_errors)
            if extraction_raw is not None:
                raw_llm_output = extraction_raw
            active_type, extracted_data, outcome_note = apply_empty_invoice_outcome(
                active_type, extracted_data, extracted_text, extraction_errors
            )
            if outcome_note:
                errors.append(outcome_note)
        status = decide_processing_status(
            has_ocr_text=True,
            document_ai_status=str(analysis.get("status")),
            pipeline_failed=False,
            has_quality_errors=bool(errors),
        )
        return _response(
            document_type=active_type,
            source_name=source_name,
            extracted_text=extracted_text,
            extracted_data=extracted_data,
            analysis=analysis,
            status=status,
            errors=errors,
            ocr_payload=ocr_payload,
            raw_llm_output=raw_llm_output,
            classification=classification,
        )
    except Exception as exc:
        logger.exception("Document processing failed for %s", file_path)
        errors.append(str(exc))
        if prepared is not None:
            del prepared
            gc.collect()
        if analysis is None:
            analysis = _safe_analysis()
        return _response(
            document_type=active_type,
            source_name=source_name,
            extracted_text=extracted_text,
            extracted_data=empty_extracted_data(active_type),
            analysis=analysis,
            status="failed",
            errors=errors,
            ocr_payload=ocr_payload,
            raw_llm_output=raw_llm_output,
            classification=classification,
        )


def _extract_by_page(document_type: str, extracted_text: str, pages: list, llm: LLMService):
    """Extract once when the OCR fits one chunk. Otherwise merge page chunks.

    Each chunk carries its page number. A repeated page block is sent once.
    A value is grounded on that page's OCR text. A value found only on a later
    page is kept when the other chunks do not disagree. EasyOCR is already
    closed by the OCR service before this runs.
    """
    page_texts = [page.text for page in pages]
    chunks, notes = split_page_texts(page_texts, settings.llm_max_chars, settings.llm_max_chunks)
    if not chunks and extracted_text.strip():
        chunks = [{"page_number": 1, "text": extracted_text, "page_text": extracted_text}]
    if len(chunks) <= 1:
        chunk = chunks[0] if chunks else {"page_number": 1, "text": extracted_text, "page_text": extracted_text}
        data, raw, errors = _extract_chunk(document_type, chunk, llm)
        return data, raw, notes + errors
    partials = []
    raw_parts = []
    errors = list(notes)
    for index, chunk in enumerate(chunks, start=1):
        data, raw, chunk_errors = _extract_chunk(document_type, chunk, llm)
        errors.extend(
            f"Page {chunk['page_number']} chunk {index}: {item}" for item in chunk_errors
        )
        partials.append(data)
        if raw:
            raw_parts.append(raw)
    merged, conflicts = merge_extracted_fields(partials, FIELDS_BY_TYPE[document_type])
    errors.extend(conflicts)
    errors.append(
        f"Extraction used {len(chunks)} LLM chunks. A field was kept only when every "
        "non-null grounded value agreed. Disagreements were set to null."
    )
    return merged, ("\n".join(raw_parts) if raw_parts else None), errors


def _extract_chunk(document_type: str, chunk: dict, llm: LLMService):
    prompt = f"Page {chunk['page_number']}:\n{chunk['text']}"
    return extract_document(document_type, prompt, llm, grounding_text=chunk["page_text"])


def apply_empty_invoice_outcome(
    document_type: str,
    extracted_data: dict,
    ocr_text: str,
    extraction_errors: list[str] | None = None,
) -> tuple[str, dict, str | None]:
    """Separate an empty schema from a model failure.

    Classification is decided from the title, headings, and vocabulary before
    this function runs. A missing word does not relabel the document here.
    Valid JSON with every field null is an empty extraction. Invalid JSON or
    an Ollama error is a model failure. Missing fields stay null.
    """
    del ocr_text
    if not extracted_data:
        return document_type, extracted_data, None
    if any(value is not None for value in extracted_data.values()):
        return document_type, extracted_data, None
    llm_failed = _llm_failed(extraction_errors)
    if document_type == "invoice":
        note = LLM_INVOICE_FAILURE_MESSAGE if llm_failed else UNGROUNDED_INVOICE_MESSAGE
        return document_type, extracted_data, note
    if document_type in {"contract", "form", "administrative"}:
        note = LLM_FAILURE_MESSAGE if llm_failed else EMPTY_EXTRACTION_MESSAGE
        return document_type, extracted_data, note
    return document_type, extracted_data, None


def _llm_failed(extraction_errors: list[str] | None) -> bool:
    for item in extraction_errors or []:
        if "Invalid JSON" in item or "Ollama" in item:
            return True
    return False


def decide_processing_status(
    *,
    has_ocr_text: bool,
    document_ai_status: str,
    pipeline_failed: bool,
    has_quality_errors: bool,
) -> str:
    """Map module results to processed, partial, or failed.

    OCR plus a local extraction is partial while document AI did not run.
    """
    if pipeline_failed or not has_ocr_text:
        return "failed"
    if document_ai_status in {"not_run", "unavailable"}:
        return "partial"
    if has_quality_errors:
        return "partial"
    return "processed"


def _parse_ocr_engine(value: str | None) -> tuple[str, str | None]:
    selected = (value or settings.ocr_engine or "easyocr").strip().lower()
    if selected in {"easyocr", "paddleocr", "tesseract"}:
        return selected, None
    return "easyocr", (
        f"OCR engine {value!r} is not one of easyocr, paddleocr, tesseract. "
        "No OCR text was invented."
    )


def _parse_requested_type(value: str | None) -> tuple[str | None, str | None]:
    if value is None:
        return None, None
    if not isinstance(value, str) or not value.strip():
        return None, "document_type is empty. Expected invoice, contract, form, administrative, or unknown."
    label = normalize_document_type(value)
    if label is None:
        return None, (
            f"document_type {value!r} is not one of invoice, contract, form, administrative, unknown."
        )
    return label, None


def _safe_keywords(extracted_text: str) -> dict:
    try:
        return extract_keywords(
            extracted_text,
            language=yake_language(settings.easyocr_languages),
        )
    except Exception as exc:
        return {
            "engine": "yake",
            "language": yake_language(settings.easyocr_languages),
            "executed": False,
            "keywords": [],
            "yake_path": str(YAKE_TARGET),
            "reason": f"Keyword extraction failed and no keyword was invented: {exc}",
        }


def _safe_analysis() -> dict:
    try:
        return analyze_document()
    except Exception as exc:
        return {
            "model": None,
            "status": "not_run",
            "detail": f"LayoutLM and Donut were not executed: {exc}",
            "layoutlm": {"status": "unavailable", "executed": False, "reason": str(exc)},
            "donut": {"status": "unavailable", "executed": False, "reason": str(exc)},
        }


def _empty_ocr() -> dict:
    return {"engine": None, "page_count": 0, "full_text": "", "pages": [], "errors": []}


def _classification_not_run() -> dict:
    return {"source": "not_run", "model": None, "document_type": None, "raw_llm_output": None}


def _unexecuted_components(executed_engine: str | None = None) -> list[dict]:
    reports = []
    selected = (executed_engine or "").strip().lower()
    for engine in (PaddleOCREngine(), TesseractEngine()):
        try:
            available, detail = engine.is_available()
        except Exception as exc:
            available, detail = False, str(exc)
        ran = selected == engine.name
        reports.append(
            {
                "name": engine.name,
                "status": "executed" if ran else ("available" if available else "unavailable"),
                "executed": ran,
                "detail": (
                    f"{engine.name} executed for this document."
                    if ran
                    else detail
                ),
            }
        )
    return reports


def _response(
    document_type: str,
    source_name: str,
    extracted_text: str,
    extracted_data: dict,
    analysis: dict,
    status: str,
    errors: list[str],
    ocr_payload: dict,
    raw_llm_output: str | None,
    classification: dict,
) -> dict:
    return {
        "document_type": document_type,
        "source_name": source_name,
        "extracted_text": extracted_text,
        "extracted_data": extracted_data,
        "document_analysis": analysis,
        "processing_status": status,
        "errors": errors,
        "ocr": ocr_payload,
        "raw_llm_output": raw_llm_output,
        "classification": classification,
        "field_evidence": build_field_evidence(extracted_data, extracted_text),
        "ocr_quality": assess_ocr_quality(extracted_text),
        "fields_to_verify": fields_to_verify(document_type, extracted_data, extracted_text),
        "unexecuted_components": _unexecuted_components((ocr_payload or {}).get("engine")),
        "ocr_comparison": {
            "status": "not_run",
            "detail": "PaddleOCR and Tesseract were not executed, so no engine comparison was produced.",
        },
        "keywords": _safe_keywords(extracted_text),
        "models_used": _models_used(ocr_payload, classification, analysis),
    }


def _models_used(ocr_payload: dict, classification: dict, analysis: dict) -> dict:
    """Record the models that actually ran for this document. Unused models stay unused."""
    layout = (analysis or {}).get("layoutlm") or {}
    donut = (analysis or {}).get("donut") or {}
    business = (classification or {}).get("business_classifier") or {}
    return {
        "ocr_engine": (ocr_payload or {}).get("engine"),
        "classification_llm": (classification or {}).get("model") or (classification or {}).get("source"),
        "business_classifier": business.get("model_version") or (classification or {}).get("business_model_version"),
        "business_classifier_used_for_decision": bool((classification or {}).get("business_used_for_decision")),
        "invoice_trained": False,
        "layoutlm_executed": bool(layout.get("executed")),
        "layoutlm_status": layout.get("status"),
        "donut_executed": bool(donut.get("executed")),
        "donut_status": donut.get("status"),
        "layoutlm_improved_integrated": False,
    }
