"""Parse a JSON object from a local model response without adding business values."""

from __future__ import annotations

import json
import re


def parse_json_object(text: str) -> tuple[dict | None, str | None]:
    if text is None or not str(text).strip():
        return None, "The model returned an empty response."
    candidate = _extract_candidate(str(text))
    try:
        value = json.loads(candidate)
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON: {exc.msg}"
    if not isinstance(value, dict):
        return None, "The model response is not a JSON object."
    return value, None


def _extract_candidate(text: str) -> str:
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        return fenced.group(1)
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return text[start : end + 1]
    return text.strip()
