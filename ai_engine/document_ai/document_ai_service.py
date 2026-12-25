"""Record LayoutLM and Donut honestly. Unavailable models are not marked completed."""

from __future__ import annotations

from ai_engine.document_ai.common import env_flag
from ai_engine.document_ai.donut_engine import generate_donut_page, inspect_donut
from ai_engine.document_ai.layoutlm_engine import inspect_layoutlm, normalize_ocr_word_boxes, run_layoutlm
from ai_engine.system_probe import DONUT_MIN_FREE_BYTES, model_load_block


def analyze_document(pages: list | None = None, ocr_pages: list | None = None) -> dict:
    """Inspect local models and run one only when weights, tokens, and RAM allow it.

    A missing model stays not_run or unavailable. No placeholder text is created.
    Donut may generate page text when LayoutLM did not run and RAM allows it.
    That Donut text is analysis only. EasyOCR remains the default OCR engine.
    """
    layout_enabled = env_flag("IDP_ENABLE_LAYOUTLM", True)
    donut_enabled = env_flag("IDP_ENABLE_DONUT", True)
    if layout_enabled:
        layout = _layout_report(inspect_layoutlm(), ocr_pages)
    else:
        layout = {
            "status": "not_run",
            "executed": False,
            "reason": "LayoutLM is disabled by IDP_ENABLE_LAYOUTLM.",
        }
    if donut_enabled:
        donut = _donut_report(inspect_donut(), pages, layout_executed=bool(layout.get("executed")))
    else:
        donut = {
            "status": "not_run",
            "executed": False,
            "reason": "Donut is disabled by IDP_ENABLE_DONUT.",
        }
    layout["layoutlmv3_enabled"] = env_flag("IDP_ENABLE_LAYOUTLMV3", False)
    layout["layoutlmv3_integrated_as_classifier"] = False
    if layout.get("executed") and layout.get("sequence_length"):
        return {
            "model": "layoutlm",
            "status": "completed",
            "detail": (
                "LayoutLM ran a local forward pass on OCR tokens from one call. "
                "This is not field extraction and not a dataset score."
            ),
            "layoutlm": layout,
            "donut": donut,
        }
    if donut.get("executed") and str(donut.get("text") or "").strip():
        return {
            "model": "donut",
            "status": "completed",
            "detail": (
                "Donut generated text from one page image. "
                "This is not field extraction and it does not replace EasyOCR."
            ),
            "layoutlm": layout,
            "donut": donut,
        }
    return {
        "model": None,
        "status": "not_run",
        "detail": "LayoutLM and Donut were not executed.",
        "layoutlm": layout,
        "donut": donut,
    }


def _layout_report(report: dict, ocr_pages: list | None) -> dict:
    weights_dir = report.get("weights_dir")
    if not weights_dir:
        return report
    tokens, boxes = normalize_ocr_word_boxes(ocr_pages)
    if not tokens:
        if report.get("status") != "ready":
            return report
        return {
            **report,
            "status": "not_run",
            "executed": False,
            "reason": "LayoutLM weights are present, but this call had no OCR tokens. No text was invented.",
        }
    ran = run_layoutlm(str(weights_dir), tokens, boxes)
    merged = {**report, **ran}
    if ran.get("executed"):
        merged["reason"] = None
        merged["status"] = "completed"
    return merged


def _donut_report(report: dict, pages: list | None, layout_executed: bool) -> dict:
    weights_dir = report.get("weights_dir")
    if not weights_dir:
        return report
    if layout_executed:
        return {
            **report,
            "status": "not_run",
            "executed": False,
            "reason": "Donut was not started in the same call as LayoutLM. One model is loaded at a time.",
        }
    image = _first_page_image(pages)
    if image is None:
        return report
    blocked = model_load_block("Donut", DONUT_MIN_FREE_BYTES)
    if blocked:
        return {**report, "status": "unavailable", "executed": False, "text": "", "reason": blocked}
    generated = generate_donut_page(str(weights_dir), image)
    return {**report, **generated}


def _first_page_image(pages: list | None):
    for page in pages or []:
        image = getattr(page, "image_rgb", None)
        if image is None and isinstance(page, dict):
            image = page.get("image_rgb")
        if image is not None:
            return image
    return None
