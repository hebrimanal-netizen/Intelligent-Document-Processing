"""Synthetic file validation tests. No AI pipeline is called."""

from __future__ import annotations

import pytest

from app.exceptions import AppError, PayloadTooLargeError, UnsupportedMediaError
from app.security.files import (
    sanitize_filename,
    validate_extension,
    validate_magic,
    validate_size,
)


def test_sanitize_filename_strips_paths() -> None:
    assert sanitize_filename(r"..\..\windows\secret.pdf") == "secret.pdf"
    assert ".." not in sanitize_filename("../invoice.pdf")


def test_reject_unknown_extension() -> None:
    with pytest.raises(UnsupportedMediaError):
        validate_extension("notes.txt")


def test_reject_empty_and_oversize() -> None:
    with pytest.raises(AppError):
        validate_size(0)
    with pytest.raises(PayloadTooLargeError):
        validate_size(21 * 1024 * 1024)


def test_magic_bytes_must_match_extension() -> None:
    validate_magic(b"%PDF-1.4 fake", ".pdf")
    with pytest.raises(UnsupportedMediaError):
        validate_magic(b"MZ executable", ".pdf")
    with pytest.raises(UnsupportedMediaError):
        validate_magic(b"%PDF-1.4 fake", ".png")
