"""Inference text preparation. Must match the training clip and Federal Register HTML strip."""

from __future__ import annotations

import html
import re

MAX_CHARS = 20000
HTML_TAG = re.compile(r"<[^>]+>")
WS = re.compile(r"\s+")


def clip(text: str) -> str:
    """Same clip as train_business_classifier.clip: collapse whitespace, keep 20 000 chars."""
    cleaned = WS.sub(" ", text or "").strip()
    return cleaned[:MAX_CHARS]


def strip_html(raw: str) -> str:
    """Same HTML strip as Federal Register training texts."""
    text = HTML_TAG.sub(" ", raw or "")
    return html.unescape(text)


def prepare_inference_text(ocr_text: str) -> str:
    """Prepare OCR text with the training preprocessors.

    FUNSD and CUAD training used clip() only. Federal Register training used
    strip_html() then clip(). OCR of a PDF or image is not HTML, so strip_html
    is applied first and is a no-op when no tag is present.
    """
    return clip(strip_html(ocr_text or ""))
