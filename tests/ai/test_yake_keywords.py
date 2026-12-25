"""YAKE keywords from known OCR text. No heavy model is loaded."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import settings
from ai_engine.extraction.keywords import extract_keywords, yake_language
from ai_engine.pipeline import process_document

INVOICE_TEXT = (
    "INVOICE\nSupplier: ACME SA\nInvoice number: FAC-001\nInvoice date: 2026-12-05\n"
    "Total before tax: 10000\nTax amount: 2000\nTotal including tax: 12000\nCurrency: EUR"
)
FRENCH_TEXT = (
    "PROJECT-GENERATED FIXTURE\nNOT A PUBLIC DATASET\nNOTE FRANÇAISE\n"
    "Client: Société Générale\nDate: 2026-12-07\nMontant: 1234,50 EUR\n"
    "Objet: réception du matériel déjà livré."
)


def _collapsed(text: str) -> str:
    return " ".join(text.split()).casefold()


def test_english_keywords_are_grounded_in_the_invoice_text() -> None:
    report = extract_keywords(INVOICE_TEXT, language="en")
    assert report["executed"] is True
    assert report["engine"] == "yake"
    assert report["language"] == "en"
    assert str(report["yake_file"]).upper().startswith("F:")
    assert report["keywords"]
    collapsed = _collapsed(INVOICE_TEXT)
    for item in report["keywords"]:
        assert _collapsed(item["keyword"]) in collapsed
        assert "score" in item


def test_french_keywords_are_grounded_in_the_french_note() -> None:
    report = extract_keywords(FRENCH_TEXT, language="fr")
    assert report["executed"] is True
    assert report["language"] == "fr"
    assert report["keywords"]
    collapsed = _collapsed(FRENCH_TEXT)
    for item in report["keywords"]:
        assert _collapsed(item["keyword"]) in collapsed


def test_empty_text_invents_no_keyword() -> None:
    report = extract_keywords("", language="en")
    assert report["executed"] is True
    assert report["keywords"] == []


def test_yake_stopword_failure_does_not_invent_keywords(monkeypatch) -> None:
    from ai_engine.extraction.keywords import _ensure_yake_path

    _ensure_yake_path()
    import yake

    def boom(*_args, **_kwargs):
        raise FileNotFoundError("stopwords_noLang.txt")

    monkeypatch.setattr(yake, "KeywordExtractor", boom)
    report = extract_keywords(INVOICE_TEXT, language="en")
    assert report["executed"] is False
    assert report["keywords"] == []
    assert "stopwords_noLang.txt" in str(report["reason"])
    assert "No keyword was invented" in str(report["reason"])


def test_default_language_stays_english() -> None:
    assert yake_language(settings.easyocr_languages) == "en"
    assert settings.ocr_engine == "easyocr"
    assert settings.ollama_model == "qwen2.5:1.5b"


def test_missing_document_keeps_null_fields_and_empty_keywords() -> None:
    missing = Path(r"F:\Intelligent-Document-Processing\tests\ai\fixtures\does_not_exist.pdf")
    result = process_document(str(missing), document_type="invoice")
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "invoice"
    assert all(value is None for value in result["extracted_data"].values())
    assert result["keywords"]["keywords"] == []
    assert result["ocr"]["engine"] is None
