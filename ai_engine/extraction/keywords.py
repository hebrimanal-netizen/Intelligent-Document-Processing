"""YAKE keywords taken from OCR text. Nothing is invented.

The package is loaded from F:\\idp-envs\\yake. The project Python on C: is not
modified. Keywords that are not grounded in the source text are dropped.
This extractor does not choose the document type.
"""

from __future__ import annotations

import sys
from pathlib import Path

YAKE_TARGET = Path(r"F:\idp-envs\yake")
_ALLOWED_LANGS = ("en", "fr")


def _ensure_yake_path() -> None:
    target = str(YAKE_TARGET)
    if YAKE_TARGET.is_dir() and target not in sys.path:
        sys.path.append(target)


def yake_language(languages: tuple[str, ...] | None = None) -> str:
    if languages and languages[0] in _ALLOWED_LANGS:
        return languages[0]
    return "en"


def _grounded(keyword: str, text: str) -> bool:
    if not keyword or not text:
        return False
    if keyword in text:
        return True
    collapsed_text = " ".join(text.split()).casefold()
    collapsed_keyword = " ".join(keyword.split()).casefold()
    return bool(collapsed_keyword) and collapsed_keyword in collapsed_text


def extract_keywords(
    text: str,
    language: str | None = None,
    top: int = 10,
) -> dict:
    """Return YAKE keywords that are present in text. Empty text yields no keywords."""
    source = text or ""
    lang = language if language in _ALLOWED_LANGS else "en"
    payload = {
        "engine": "yake",
        "language": lang,
        "executed": False,
        "keywords": [],
        "yake_path": str(YAKE_TARGET),
        "reason": None,
    }
    if not source.strip():
        payload["executed"] = True
        payload["reason"] = "OCR text is empty. No keyword was invented."
        return payload
    _ensure_yake_path()
    try:
        import yake
    except Exception as exc:
        payload["reason"] = f"yake could not be imported from {YAKE_TARGET}: {exc}"
        return payload
    yake_file = Path(getattr(yake, "__file__", "") or "")
    if yake_file.drive.upper() != "F:":
        payload["reason"] = f"yake was imported from {yake_file}, not from F:. No keyword was kept."
        return payload
    try:
        extractor = yake.KeywordExtractor(lan=lang, n=3, top=top)
        raw = extractor.extract_keywords(source)
    except Exception as exc:
        payload["reason"] = (
            f"yake could not extract keywords from {YAKE_TARGET}: {exc}. "
            "No keyword was invented."
        )
        return payload
    kept = []
    for item in raw:
        keyword = str(item[0]).strip()
        score = float(item[1])
        if not _grounded(keyword, source):
            continue
        kept.append({"keyword": keyword, "score": score})
    payload["executed"] = True
    payload["keywords"] = kept
    payload["yake_file"] = str(yake_file)
    payload["reason"] = None
    return payload
