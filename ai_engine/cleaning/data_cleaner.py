"""Normalize values that were already accepted as present in the OCR text."""

from __future__ import annotations

import math
import re
from typing import Any


NULL_WORDS = {"", "null", "none", "n/a", "na", "unavailable", "-", "—"}
_NUMBER = re.compile(r"(?<![A-Za-z0-9-])\d{1,3}(?:[ \u00a0]\d{3})+(?:[.,]\d+)?|(?<![A-Za-z0-9-])\d+[.,]\d+|(?<![A-Za-z0-9-])\d+")


def blank_to_none(value: Any) -> Any:
    if isinstance(value, str) and value.strip().casefold() in NULL_WORDS:
        return None
    return value


def parse_amount(value: Any) -> float | None:
    value = blank_to_none(value)
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
        if math.isnan(number) or math.isinf(number):
            return None
        return number
    text = str(value).strip().replace("\u00a0", " ").replace(" ", "")
    if text.casefold() in NULL_WORDS:
        return None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", text):
        text = text.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", text):
        text = text.replace(",", "")
    elif text.count(",") == 1 and text.count(".") == 0:
        text = text.replace(",", ".")
    text = re.sub(r"[^0-9.\-]", "", text)
    if text in {"", "-", ".", "-."}:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    if math.isnan(number) or math.isinf(number):
        return None
    return number


def json_amount(value: float) -> int | float:
    if float(value).is_integer():
        return int(value)
    return float(value)


def numbers_in_text(text: str) -> list[float]:
    found: list[float] = []
    for match in _NUMBER.finditer(text):
        number = parse_amount(match.group(0))
        if number is not None:
            found.append(number)
    return found


def compact_alnum(value: str) -> str:
    return re.sub(r"[^0-9a-z]+", "", value.casefold())
