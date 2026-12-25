"""Short OCR excerpts for values that were already grounded. Nothing is invented."""

from __future__ import annotations

import re
from typing import Any


def build_field_evidence(extracted_data: dict | None, ocr_text: str) -> dict[str, str]:
    """Return one excerpt per kept field. Null fields are omitted. Keys are not renamed."""
    evidence: dict[str, str] = {}
    for field, value in (extracted_data or {}).items():
        excerpt = _excerpt_for_value(value, ocr_text or "")
        if excerpt:
            evidence[str(field)] = excerpt
    return evidence


def _excerpt_for_value(value: Any, ocr_text: str) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        parts = [item for item in (_excerpt_for_value(entry, ocr_text) for entry in value) if item]
        return " | ".join(parts) if parts else None
    needle = _needle(value)
    if not needle:
        return None
    index = ocr_text.find(needle)
    if index < 0:
        return None
    start = max(0, index - 40)
    end = min(len(ocr_text), index + len(needle) + 40)
    return re.sub(r"\s+", " ", ocr_text[start:end]).strip()


def _needle(value: Any) -> str:
    if isinstance(value, bool):
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, int):
        return str(value)
    return str(value).strip()
