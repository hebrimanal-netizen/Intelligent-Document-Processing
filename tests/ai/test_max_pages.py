"""Page-cap checks. They render a tiny PDF and do not call OCR or a model."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import resolve_max_pages, settings
from ai_engine.preprocessing.pdf_processor import render_pdf


def _three_page_pdf(path: Path) -> Path:
    import pymupdf

    document = pymupdf.open()
    try:
        for number in (1, 2, 3):
            page = document.new_page(width=200, height=200)
            page.insert_text((20, 40), f"page {number}", fontname="helv", fontsize=12)
        document.save(path)
    finally:
        document.close()
    return path


def test_omitted_page_limit_keeps_the_default() -> None:
    assert resolve_max_pages(None) == (11, None)
    assert resolve_max_pages("") == (11, None)
    assert resolve_max_pages("   ") == (11, None)


def test_invalid_and_zero_page_limits_do_not_become_unlimited() -> None:
    invalid_value, invalid_note = resolve_max_pages("abc")
    zero_value, zero_note = resolve_max_pages("0")
    negative_value, negative_note = resolve_max_pages("-2")
    assert invalid_value == 11
    assert zero_value == 11
    assert negative_value == 11
    assert invalid_note is not None and "not an integer" in invalid_note
    assert zero_note is not None and "not a positive" in zero_note
    assert negative_note is not None
    assert resolve_max_pages("2") == (2, None)


def test_a_multipage_pdf_never_exceeds_the_requested_limit(tmp_path: Path) -> None:
    pdf_path = _three_page_pdf(tmp_path / "three.pdf")
    two_pages, two_warnings = render_pdf(pdf_path, page_limit=2)
    assert [page.page_number for page in two_pages] == [1, 2]
    assert any("Only the first 2" in item for item in two_warnings)
    none_rendered, zero_warnings = render_pdf(pdf_path, page_limit=0)
    assert none_rendered == []
    assert any("not positive" in item for item in zero_warnings)
    default_pages, _default_warnings = render_pdf(pdf_path, page_limit=None)
    assert len(default_pages) == min(3, settings.max_pages)
    assert len(default_pages) <= settings.max_pages
