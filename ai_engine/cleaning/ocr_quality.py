"""Score OCR text quality. Noisy text is not treated as a reliable extraction source."""

from __future__ import annotations

import re
from typing import Any

_TOKEN = re.compile(r"\S+")
_ALNUM = re.compile(r"[0-9A-Za-zÀ-ÿ]")
_VOWEL = re.compile(r"[aeiouyAEIOUYÀ-ÿ]")
_LONG_REPEAT = re.compile(r"(.)\1{3,}")
_NOISE_MARK = re.compile(r"[|\\/_=~`]{2,}|[^\w\sÀ-ÿ.,;:!?()'\"%€$+\-/#]")


def _token_is_noisy(token: str) -> bool:
    if not token:
        return True
    if "\ufffd" in token or "Ã" in token:
        return True
    if _LONG_REPEAT.search(token):
        return True
    alnum = len(_ALNUM.findall(token))
    if alnum == 0:
        return True
    if alnum / max(len(token), 1) < 0.5:
        return True
    letters = [char for char in token if char.isalpha()]
    if len(letters) >= 5 and not _VOWEL.search(token) and not token.isupper():
        return True
    return False


def assess_ocr_quality(text: str) -> dict[str, Any]:
    """Return a measured noise report. Empty text is unusable, not invented."""
    raw = text or ""
    tokens = _TOKEN.findall(raw)
    if not raw.strip() or not tokens:
        return {
            "usable": False,
            "too_noisy": True,
            "score": 0.0,
            "token_count": 0,
            "noisy_token_ratio": 1.0,
            "single_char_ratio": 1.0,
            "reason": "OCR text is empty. No field was invented.",
        }
    noisy = sum(1 for token in tokens if _token_is_noisy(token))
    singles = sum(1 for token in tokens if len(token) == 1)
    noisy_ratio = noisy / len(tokens)
    single_ratio = singles / len(tokens)
    mark_hits = len(_NOISE_MARK.findall(raw))
    score = 1.0 - min(1.0, noisy_ratio * 0.7 + single_ratio * 0.2 + min(mark_hits, 20) / 80)
    too_noisy = noisy_ratio >= 0.35 or single_ratio >= 0.45 or score < 0.55
    return {
        "usable": not too_noisy,
        "too_noisy": too_noisy,
        "score": round(score, 4),
        "token_count": len(tokens),
        "noisy_token_ratio": round(noisy_ratio, 4),
        "single_char_ratio": round(single_ratio, 4),
        "reason": (
            "OCR text is too noisy to treat extracted strings as reliable."
            if too_noisy
            else None
        ),
    }


def fields_to_verify(document_type: str | None, extracted_data: dict | None, ocr_text: str) -> list[str]:
    """Mark kept contract/administrative fields when OCR is too noisy. Invoice is unchanged."""
    if document_type not in {"contract", "form", "administrative"}:
        return []
    quality = assess_ocr_quality(ocr_text)
    data = extracted_data or {}
    marked: list[str] = []
    for field, value in data.items():
        if value is None or value == "" or value == []:
            marked.append(field)
            continue
        if quality.get("too_noisy") or value_looks_noisy(value):
            marked.append(field)
    return marked


def value_looks_noisy(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, list):
        return any(value_looks_noisy(item) for item in value)
    text = str(value).strip()
    if not text:
        return False
    tokens = _TOKEN.findall(text)
    if not tokens:
        return True
    noisy = sum(1 for token in tokens if _token_is_noisy(token))
    return noisy / len(tokens) >= 0.5
