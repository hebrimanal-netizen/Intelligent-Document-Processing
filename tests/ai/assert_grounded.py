"""Check that non-null JSON values occur in OCR text. This does not call a model."""

from __future__ import annotations

from ai_engine.cleaning.data_cleaner import compact_alnum, numbers_in_text
from ai_engine.cleaning.validation_service import _important_present


def assert_values_grounded(value: object, ocr_text: str, *, field: str | None = None) -> None:
    if value is None:
        return
    if isinstance(value, dict):
        for key, item in value.items():
            assert_values_grounded(item, ocr_text, field=str(key))
        return
    if isinstance(value, list):
        for item in value:
            assert_values_grounded(item, ocr_text, field=field)
        return
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise AssertionError(f"Unexpected extracted value {value!r}")
    if isinstance(value, (int, float)):
        assert any(abs(candidate - float(value)) < 0.001 for candidate in numbers_in_text(ocr_text))
        return
    if compact_alnum(value) in compact_alnum(ocr_text):
        return
    # Pipeline keeps important_information when OCR split or reordered the same words.
    if field == "important_information" and _important_present(value, ocr_text):
        return
    raise AssertionError(f"{field or 'value'} {value!r} is not grounded in the OCR text")
