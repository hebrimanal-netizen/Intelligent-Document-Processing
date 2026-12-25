"""Re-read the CDC after the cue classifier. Does not overwrite older CDC JSON."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.pipeline import process_document

CDC_PATH = Path(r"C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf")
DIAGNOSIS = ROOT / "reports" / "CLASSIFICATION_DIAGNOSIS.md"


def main() -> None:
    if not DIAGNOSIS.is_file():
        raise SystemExit(f"Diagnosis file is missing: {DIAGNOSIS}")
    if not CDC_PATH.is_file():
        raise SystemExit(f"CDC PDF is missing: {CDC_PATH}")
    before = CDC_PATH.read_bytes()
    result = process_document(str(CDC_PATH))
    if CDC_PATH.read_bytes() != before:
        raise SystemExit("CDC PDF bytes changed.")
    destination = ROOT / "tests" / "ai" / "real_cdc_classification_after.json"
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    classification = result.get("classification") or {}
    print(json.dumps({
        "sha256": hashlib.sha256(before).hexdigest(),
        "document_type": result["document_type"],
        "model_document_type": classification.get("document_type"),
        "final_document_type": classification.get("final_document_type"),
        "raw_llm_output": classification.get("raw_llm_output"),
        "processing_status": result["processing_status"],
        "ocr_pages": result["ocr"]["page_count"],
        "extracted_data": result["extracted_data"],
        "field_evidence": result.get("field_evidence"),
        "errors": result["errors"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
