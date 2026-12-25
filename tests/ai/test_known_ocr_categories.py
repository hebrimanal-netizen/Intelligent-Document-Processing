"""Classification and JSON on OCR text already stored. EasyOCR is not loaded.

The invoice, contract, form, and administrative files are project fixtures or a
previous local run. This test does not score a public dataset.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.extraction.schemas import DOCUMENT_TYPES, FIELDS_BY_TYPE
from ai_engine.llm.document_cues import decide_document_type
from tests.ai.assert_grounded import assert_values_grounded

AI_DIR = ROOT / "tests" / "ai"
CATEGORY_FILES = (
    ("real_invoice_after_classifier.json", "invoice"),
    ("real_generated_contract_after_classifier.json", "contract"),
    ("real_generated_form_after_classifier.json", "form"),
    ("real_generated_administrative_after_classifier.json", "administrative"),
)


def _load(name: str) -> dict:
    return json.loads((AI_DIR / name).read_text(encoding="utf-8"))


def test_known_ocr_keeps_the_four_categories_and_grounds_json() -> None:
    assert set(DOCUMENT_TYPES) == {"invoice", "contract", "form", "administrative", "unknown"}
    seen = set()
    for name, expected in CATEGORY_FILES:
        payload = _load(name)
        assert payload["document_type"] == expected
        assert expected in FIELDS_BY_TYPE
        model_label = payload["classification"]["document_type"]
        final, _note = decide_document_type(model_label, payload["extracted_text"])
        assert final == expected
        assert payload["classification"]["final_document_type"] == expected
        assert set(payload["extracted_data"]) == set(FIELDS_BY_TYPE[expected])
        assert_values_grounded(payload["extracted_data"], payload["extracted_text"])
        evidence = payload["field_evidence"]
        kept = {field for field, value in payload["extracted_data"].items() if value is not None}
        assert set(evidence).issubset(kept)
        for field, value in payload["extracted_data"].items():
            if value is None:
                assert field not in evidence
        assert payload["document_analysis"]["status"] == "not_run"
        assert payload["document_analysis"]["layoutlm"]["executed"] is False
        assert payload["document_analysis"]["donut"]["executed"] is False
        assert payload["processing_status"] == "partial"
        assert payload["ocr"]["engine"] == "easyocr"
        seen.add(expected)
    assert seen == {"invoice", "contract", "form", "administrative"}


def test_known_cdc_ocr_stays_unknown() -> None:
    payload = _load("real_cdc_classification_after.json")
    assert payload["document_type"] == "unknown"
    assert payload["extracted_data"] == {}
    final, note = decide_document_type(
        payload["classification"]["document_type"],
        payload["extracted_text"],
    )
    assert final == "unknown"
    assert final != "administrative"
    assert note is not None
    assert payload["classification"]["final_document_type"] == "unknown"
    assert payload["processing_status"] == "partial"


def test_known_memo_ocr_is_not_an_invoice() -> None:
    payload = _load("real_unknown_mention_memo.json")
    assert payload["document_type"] == "unknown"
    assert payload["extracted_data"] == {}
    final, note = decide_document_type(
        payload["classification"]["document_type"],
        payload["extracted_text"],
    )
    assert final == "unknown"
    assert note is not None
    assert "not an invoice" in note
