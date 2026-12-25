"""YAKE on stored OCR text of the four official categories. No heavy model is loaded."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.extraction.keywords import extract_keywords

AI_DIR = ROOT / "tests" / "ai"
CASES = (
    ("real_invoice_after_classifier.json", "en"),
    ("real_generated_contract_after_classifier.json", "en"),
    ("real_generated_form_after_classifier.json", "en"),
    ("real_generated_administrative_after_classifier.json", "en"),
)


def _collapsed(text: str) -> str:
    return " ".join(text.split()).casefold()


def test_yake_keywords_stay_grounded_on_the_four_stored_ocr_texts() -> None:
    for name, language in CASES:
        payload = json.loads((AI_DIR / name).read_text(encoding="utf-8"))
        text = payload["extracted_text"]
        assert text.strip()
        report = extract_keywords(text, language=language)
        assert report["executed"] is True
        assert report["engine"] == "yake"
        assert report["keywords"]
        source = _collapsed(text)
        for item in report["keywords"]:
            assert _collapsed(item["keyword"]) in source


def test_french_accents_stay_in_grounded_keywords() -> None:
    text = (
        "NOTE FRANÇAISE\nClient: Société Générale\n"
        "Objet: réception du matériel déjà livré."
    )
    report = extract_keywords(text, language="fr")
    assert report["executed"] is True
    assert report["language"] == "fr"
    joined = " ".join(item["keyword"] for item in report["keywords"])
    assert "Société" in text
    assert report["keywords"]
    source = _collapsed(text)
    for item in report["keywords"]:
        assert _collapsed(item["keyword"]) in source
    assert "Societe" not in joined or "Société" in joined


def test_short_text_does_not_invent_a_keyword() -> None:
    report = extract_keywords("FAC-001", language="en")
    assert report["executed"] is True
    source = _collapsed("FAC-001")
    for item in report["keywords"]:
        assert _collapsed(item["keyword"]) in source
