"""Ask the local model which schema to use, then check title and vocabulary cues.

Invoice stays on the Qwen + heading rules path. The 3-class business model may
propose contract, form, or administrative only when that path did not already
accept a label. The business model never predicts invoice and never overwrites
an invoice already recognised by the invoice pipeline. A form score on an
invoice is diagnostic only: the displayed category stays invoice.
"""

from __future__ import annotations

from ai_engine.classification.business_classifier import predict_business_type
from ai_engine.config import settings
from ai_engine.extraction.schemas import normalize_document_type
from ai_engine.llm.document_cues import (
    build_classification_brief,
    collect_document_cues,
    decide_document_type,
)
from ai_engine.llm.llm_service import LLMService
from ai_engine.llm.prompts import CLASSIFY_SYSTEM_PROMPT, classify_user_prompt


def _seal_business(business: dict | None, *, used_for_decision: bool, reason: str | None) -> dict:
    sealed = dict(business or {})
    sealed["accepted_raw"] = bool((business or {}).get("accepted"))
    sealed["used_for_decision"] = used_for_decision
    if not used_for_decision:
        sealed["accepted"] = False
        if reason:
            sealed["reason"] = reason
        if sealed.get("label") in {"contract", "form", "administrative"}:
            sealed["diagnostic_label"] = sealed.get("predicted") or sealed.get("label")
        sealed["label"] = "unknown"
    else:
        sealed["accepted"] = True
        sealed["reason"] = None
    return sealed


def classify_document(
    ocr_text: str,
    llm: LLMService | None = None,
    page_texts: list[str] | None = None,
) -> tuple[str, str | None, list[str], str | None, dict]:
    """Return the final label, raw model text, errors, the raw Qwen label, and routing details.

    The Qwen label is None when the model did not return an accepted label.
    A mention of factures does not become invoice. An uncertain result stays unknown.
    """
    service = llm or LLMService()
    pages = page_texts if page_texts is not None else [ocr_text or ""]
    brief, truncated = build_classification_brief(pages, settings.llm_max_chars)
    errors: list[str] = []
    details: dict = {
        "routing": None,
        "invoice_trained": False,
        "business_classifier": None,
        "displayed_category": "unknown",
        "business_used_for_decision": False,
    }
    if truncated:
        errors.append(
            "OCR text was truncated before classification. extracted_text still contains the full OCR text."
        )
    parsed, raw, llm_errors = service.complete_json(
        CLASSIFY_SYSTEM_PROMPT,
        classify_user_prompt(brief),
        num_predict=120,
    )
    errors.extend(llm_errors)
    business = predict_business_type(ocr_text or "")
    details["business_classifier"] = business
    if parsed is None:
        errors.append("Classification failed. document_type is unknown and no schema was extracted.")
        details["routing"] = "qwen_failed"
        details["business_classifier"] = _seal_business(
            business,
            used_for_decision=False,
            reason="Qwen classification failed. The 3-class model was not used as the displayed category.",
        )
        return "unknown", raw, errors, None, details
    label = normalize_document_type(parsed.get("document_type"))
    if label is None:
        errors.append(
            f"Classification label {parsed.get('document_type')!r} is not an accepted label. "
            "document_type is unknown and no schema was extracted."
        )
        details["routing"] = "qwen_invalid_label"
        details["business_classifier"] = _seal_business(
            business,
            used_for_decision=False,
            reason="Qwen returned an invalid label. The 3-class model was not used as the displayed category.",
        )
        return "unknown", raw, errors, None, details
    final, note = decide_document_type(label, ocr_text or "")
    if note:
        errors.append(note)
    cues = collect_document_cues(ocr_text or "")
    if final == "invoice":
        details["routing"] = "invoice_pipeline"
        details["displayed_category"] = "invoice"
        details["business_classifier"] = _seal_business(
            business,
            used_for_decision=False,
            reason=(
                "Invoice recognised by the invoice pipeline. The 3-class model "
                f"proposed {business.get('predicted')} as a diagnostic score only. "
                "invoice is not a trained class of that checkpoint. Displayed category is invoice."
            ),
        )
        details["business_used_for_decision"] = False
        return "invoice", raw, errors, label, details
    invoice_cues = bool(cues["invoice_heading"] or cues["invoice_mention_only"])
    if invoice_cues:
        details["routing"] = "invoice_guard"
        details["displayed_category"] = "unknown"
        details["business_classifier"] = _seal_business(
            business,
            used_for_decision=False,
            reason=(
                "Invoice cues were present without a confirmed invoice heading. "
                "The 3-class model was not allowed to replace that refusal."
            ),
        )
        if final != "unknown":
            errors.append(
                "Invoice cues were present without a confirmed invoice heading. "
                "The 3-class model was not allowed to replace that refusal. "
                "document_type was set to unknown."
            )
        elif label == "invoice":
            errors.append(
                "There is no invoice heading. A mention of factures or invoices is not an invoice. "
                "document_type was set to unknown."
            )
        return "unknown", raw, errors, label, details
    if cues["specification"]:
        details["routing"] = "specification_guard"
        details["displayed_category"] = final
        details["business_classifier"] = _seal_business(
            business,
            used_for_decision=False,
            reason="A cahier des charges guard decided the category. The 3-class model was not used.",
        )
        return final, raw, errors, label, details
    if final in {"contract", "form", "administrative"}:
        details["routing"] = "qwen_rules_accepted"
        details["displayed_category"] = final
        details["business_classifier"] = _seal_business(
            business,
            used_for_decision=False,
            reason="Qwen and heading rules accepted the category. The 3-class model was not used for display.",
        )
        return final, raw, errors, label, details
    if business.get("accepted") and business.get("label") in {"contract", "form", "administrative"}:
        details["routing"] = "business_classifier"
        details["displayed_category"] = str(business["label"])
        details["business_used_for_decision"] = True
        details["business_classifier"] = _seal_business(business, used_for_decision=True, reason=None)
        errors.append(
            "Qwen and heading rules did not accept a category. "
            f"The 3-class model proposed {business['label']} with score {business['score']:.4f}."
        )
        return str(business["label"]), raw, errors, label, details
    details["routing"] = "unknown_refusal"
    details["displayed_category"] = "unknown"
    details["business_classifier"] = _seal_business(
        business,
        used_for_decision=False,
        reason=business.get("reason") or "business classifier refused",
    )
    reason = business.get("reason") or "business classifier refused"
    errors.append(
        "document_type is unknown. The 3-class model did not accept a category: "
        f"{reason} No schema was extracted."
    )
    return "unknown", raw, errors, label, details
