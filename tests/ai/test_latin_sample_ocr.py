"""Real EasyOCR on one English invoice page and one project-generated French note.

Latin weights must already be on disk. This test does not download them.
Skipped when latin_g2.pth is absent. It fails if the French run drops every accent
that the fixture printed, because that would not show the Latin model working.
"""

from __future__ import annotations

import gc
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.ocr.easyocr_engine import EasyOCREngine
from ai_engine.preprocessing.preprocessing_service import prepare_document
from tests.ai.generated_fixtures import FRENCH_NOTE_LINES, create_french_note

LATIN_PATH = Path(r"F:\Intelligent-Document-Processing\models\easyocr\latin_g2.pth")
ENGLISH_PATH = Path(r"F:\Intelligent-Document-Processing\models\easyocr\english_g2.pth")
EXPECTED_LATIN_MD5 = "469869130aad1a34e8f9086f4262bc59"
INVOICE_PATH = ROOT / "tests" / "ai" / "fixtures" / "sample_invoice.pdf"
FRENCH_PATH = ROOT / "tests" / "ai" / "fixtures" / "generated_french_note.pdf"


def test_english_and_french_sample_ocr() -> None:
    if not LATIN_PATH.is_file() or not ENGLISH_PATH.is_file():
        pytest.skip("EasyOCR English or Latin weights are not on disk")
    digest = hashlib.md5(LATIN_PATH.read_bytes()).hexdigest()
    if digest != EXPECTED_LATIN_MD5:
        pytest.fail(f"latin_g2.pth MD5 is {digest}, expected {EXPECTED_LATIN_MD5}")
    create_french_note(FRENCH_PATH)
    english = _read(INVOICE_PATH, ("en",))
    gc.collect()
    french = _read(FRENCH_PATH, ("fr",))
    destination = ROOT / "tests" / "ai" / "latin_sample_ocr.json"
    if not destination.exists():
        destination.write_text(
            json.dumps(
                {
                    "english_source": str(INVOICE_PATH),
                    "french_source": str(FRENCH_PATH),
                    "french_fixture": "PROJECT-GENERATED FIXTURE",
                    "latin_md5": digest,
                    "english_text": english,
                    "french_text": french,
                    "printed_french_lines": list(FRENCH_NOTE_LINES),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    assert "ACME" in english or "FAC-001" in english
    accented = [char for char in "éèêàçÉ" if char in french]
    if not accented:
        pytest.fail(f"French OCR dropped the accents. Text was: {french}")
    assert "2026-12-07" in french or "2026" in french
    assert "1234" in french or "234" in french


def _read(path: Path, languages: tuple[str, ...]) -> str:
    prepared = prepare_document(str(path))
    engine = EasyOCREngine(languages=languages, download_enabled=False)
    try:
        page = engine.extract_page(prepared.pages[0].image_rgb, 1)
        return page.text
    finally:
        engine.close()
        del prepared
        gc.collect()
