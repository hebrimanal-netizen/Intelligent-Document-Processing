"""Real pipeline on the user CDC PDF. The file is outside the repo and is not modified.

This is not an invoice test. The model chooses the schema. No field is invented.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.extraction.schemas import DOCUMENT_TYPES, FIELDS_BY_TYPE
from ai_engine.pipeline import process_document
from tests.ai.assert_document_ai import assert_document_ai_honest
from tests.ai.assert_grounded import assert_values_grounded

CDC_PATH = Path(r"C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf")


def test_real_cdc_pdf_is_not_forced_to_invoice() -> None:
    assert CDC_PATH.is_file()
    before = CDC_PATH.read_bytes()
    result = process_document(str(CDC_PATH))
    report_path = ROOT / "tests" / "ai" / "real_cdc.json"
    if not report_path.exists():
        report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    assert CDC_PATH.read_bytes() == before
    assert result["document_type"] in DOCUMENT_TYPES
    assert result["document_type"] != "invoice"
    assert_document_ai_honest(result["document_analysis"])
    assert result["processing_status"] in {"partial", "processed", "failed"}
    assert result["ocr_comparison"]["status"] == "not_run"
    if result["document_type"] == "unknown":
        assert result["extracted_data"] == {}
    else:
        assert set(result["extracted_data"]) == set(FIELDS_BY_TYPE[result["document_type"]])
    assert_values_grounded(result["extracted_data"], result["extracted_text"])
