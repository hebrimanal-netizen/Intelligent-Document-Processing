"""Normalize OCR whitespace without changing numbers or references."""

from __future__ import annotations

import re


def clean_ocr_text(text: str) -> str:
    cleaned = text.replace("\x0c", "\n").replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r" *\n *", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()
