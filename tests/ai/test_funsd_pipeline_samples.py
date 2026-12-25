"""Real process_document calls on two FUNSD test images. Nothing is mocked.

FUNSD is a form dataset. Null fields are accepted when they are not grounded.
Skipped when the FUNSD copy is absent.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.datasets.funsd import FUNSD_TEST_OCR_SUBSET, default_funsd_root
from ai_engine.extraction.schemas import DOCUMENT_TYPES, FIELDS_BY_TYPE
from ai_engine.pipeline import process_document
from tests.ai.assert_document_ai import assert_document_ai_honest
from tests.ai.assert_grounded import assert_values_grounded

SAMPLE_FILES = FUNSD_TEST_OCR_SUBSET[:2]


@pytest.mark.parametrize("filename", SAMPLE_FILES)
def test_process_document_on_funsd_test_image(filename: str) -> None:
    root = default_funsd_root()
    if root is None:
        pytest.skip("FUNSD copy is not on disk")
    image = root / "testing_data" / "images" / filename
    assert image.is_file()
    result = process_document(str(image))
    destination = ROOT / "tests" / "ai" / f"real_funsd_{Path(filename).stem}.json"
    if not destination.exists():
        destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    assert result["document_type"] in DOCUMENT_TYPES
    assert_document_ai_honest(result["document_analysis"])
    assert result["processing_status"] in {"partial", "processed", "failed"}
    assert result["ocr"]["engine"] == "easyocr"
    if result["document_type"] == "unknown":
        assert result["extracted_data"] == {}
    else:
        assert set(result["extracted_data"]) == set(FIELDS_BY_TYPE[result["document_type"]])
    assert_values_grounded(result["extracted_data"], result["extracted_text"])
