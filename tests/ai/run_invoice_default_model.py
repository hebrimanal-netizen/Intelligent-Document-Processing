"""Re-run the ACME invoice with the default Qwen tag. Writes a new JSON file."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import INSTALLED_OLLAMA_MODEL, settings
from ai_engine.llm.ollama_client import OllamaClient
from ai_engine.pipeline import process_document
from tests.ai.sample_invoice import create_sample_invoice

DESTINATION = ROOT / "tests" / "ai" / "real_invoice_default_qwen.json"


def main() -> None:
    if settings.ollama_model != INSTALLED_OLLAMA_MODEL or INSTALLED_OLLAMA_MODEL != "qwen2.5:1.5b":
        raise SystemExit(
            f"Default model is {settings.ollama_model!r}, expected qwen2.5:1.5b. "
            "OLLAMA_MODEL was not cleared."
        )
    installed = OllamaClient().list_models()
    pdf_path = create_sample_invoice(ROOT / "tests" / "ai" / "fixtures" / "sample_invoice.pdf")
    result = process_document(str(pdf_path))
    DESTINATION.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    data = result["extracted_data"]
    expected = {
        "supplier": "ACME SA",
        "invoice_number": "FAC-001",
        "invoice_date": "2026-12-05",
        "due_date": None,
        "total_before_tax": 10000,
        "tax_amount": 2000,
        "total_including_tax": 12000,
        "currency": "EUR",
    }
    if result["document_type"] != "invoice" or any(data.get(key) != value for key, value in expected.items()):
        raise SystemExit(f"Invoice fields changed: {result['document_type']} {data}")
    if (result.get("classification") or {}).get("model") != "qwen2.5:1.5b":
        raise SystemExit(f"Model was not the default: {result.get('classification')}")
    print(json.dumps({
        "installed_tags": installed,
        "model": result["classification"]["model"],
        "document_type": result["document_type"],
        "extracted_data": data,
        "file": str(DESTINATION),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
