"""Real EasyOCR and Ollama runs. Nothing is mocked.

The PNG is a render of tests/ai/fixtures/sample_invoice.pdf, not a photograph.
The contract, form, and administrative PDFs are project-generated fixtures.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.extraction.schemas import FIELDS_BY_TYPE
from ai_engine.pipeline import process_document
from tests.ai.assert_document_ai import assert_document_ai_honest
from tests.ai.assert_grounded import assert_values_grounded
from tests.ai.generated_fixtures import (
    ADMINISTRATIVE_LINES,
    CONTRACT_LINES,
    FORM_LINES,
    create_generated_pdf,
    render_pdf_page_to_png,
)
from tests.ai.sample_invoice import create_sample_invoice


def _save(name: str, result: dict) -> None:
    path = ROOT / "tests" / "ai" / name
    if path.exists():
        return
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


def _assert_real_shape(result: dict) -> None:
    assert result["ocr"]["engine"] == "easyocr"
    assert result["extracted_text"].strip()
    assert_document_ai_honest(result["document_analysis"])
    assert result["processing_status"] in {"partial", "processed"}
    assert result["raw_llm_output"]
    assert result["ocr_comparison"]["status"] == "not_run"
    components = {item["name"]: item for item in result["unexecuted_components"]}
    assert components["paddleocr"]["executed"] is False
    assert components["tesseract"]["executed"] is False
    assert_values_grounded(result["extracted_data"], result["extracted_text"])
    expected = FIELDS_BY_TYPE.get(result["document_type"])
    if result["document_type"] == "unknown":
        assert result["extracted_data"] == {}
    else:
        assert expected is not None
        assert set(result["extracted_data"]) == set(expected)


def test_real_invoice_png_render() -> None:
    pdf_path = create_sample_invoice(ROOT / "tests" / "ai" / "fixtures" / "sample_invoice.pdf")
    png_path = render_pdf_page_to_png(pdf_path, ROOT / "tests" / "ai" / "fixtures" / "sample_invoice_rendered.png")
    result = process_document(str(png_path))
    _save("real_invoice_png_after_classifier.json", result)
    _assert_real_shape(result)
    assert result["document_type"] == "invoice"
    assert png_path.suffix == ".png"


def test_real_generated_contract() -> None:
    path = create_generated_pdf(ROOT / "tests" / "ai" / "fixtures" / "generated_contract.pdf", CONTRACT_LINES)
    result = process_document(str(path))
    _save("real_generated_contract_after_classifier.json", result)
    _assert_real_shape(result)
    assert "PROJECT-GENERATED FIXTURE" in result["extracted_text"]
    assert result["document_type"] == "contract"


def test_real_generated_form() -> None:
    path = create_generated_pdf(ROOT / "tests" / "ai" / "fixtures" / "generated_form.pdf", FORM_LINES)
    result = process_document(str(path))
    _save("real_generated_form_after_classifier.json", result)
    _assert_real_shape(result)
    assert "PROJECT-GENERATED FIXTURE" in result["extracted_text"]
    assert result["document_type"] == "form"


def test_real_generated_administrative() -> None:
    path = create_generated_pdf(
        ROOT / "tests" / "ai" / "fixtures" / "generated_administrative.pdf",
        ADMINISTRATIVE_LINES,
    )
    result = process_document(str(path))
    _save("real_generated_administrative_after_classifier.json", result)
    _assert_real_shape(result)
    assert "PROJECT-GENERATED FIXTURE" in result["extracted_text"]
    assert result["document_type"] == "administrative"
