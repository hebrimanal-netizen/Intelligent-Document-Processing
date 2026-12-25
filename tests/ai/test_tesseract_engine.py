"""Tesseract availability. The binary is not installed and no text is invented."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.ocr.tesseract_engine import TesseractEngine, TesseractUnavailable, find_tesseract_binary


def test_tesseract_reports_the_real_binary_state() -> None:
    engine = TesseractEngine()
    available, detail = engine.is_available()
    binary = find_tesseract_binary()
    if binary is None:
        assert available is False
        assert "not" in detail.lower()
        image = np.zeros((20, 20, 3), dtype=np.uint8)
        try:
            engine.extract_page(image, 1)
        except TesseractUnavailable as exc:
            assert "not" in str(exc).lower()
        else:
            raise AssertionError("Tesseract returned a page without a binary")
    else:
        assert available is True
        assert str(binary) in detail
