"""Language selection. The default stays English so the invoice path is unchanged."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import resolve_ocr_languages, settings


def test_omitted_and_english_stay_on_english() -> None:
    assert resolve_ocr_languages(None) == (("en",), None)
    assert resolve_ocr_languages("") == (("en",), None)
    assert resolve_ocr_languages("en") == (("en",), None)
    assert resolve_ocr_languages("EN") == (("en",), None)


def test_french_selects_latin_and_an_unknown_value_does_not() -> None:
    languages, warning = resolve_ocr_languages("fr")
    assert languages == ("fr",)
    assert warning is None
    fallback, note = resolve_ocr_languages("de")
    assert fallback == ("en",)
    assert note is not None
    assert "English is used" in note


def test_loaded_settings_do_not_switch_the_invoice_language() -> None:
    assert settings.easyocr_languages == ("en",)
