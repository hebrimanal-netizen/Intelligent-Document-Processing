"""Run the 11-page CDC through page chunks. Does not overwrite older CDC JSON files.

The PDF is read-only. EasyOCR is released inside the pipeline before Ollama.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.pipeline import process_document

CDC_PATH = Path(r"C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf")


def main() -> None:
    if not CDC_PATH.is_file():
        raise SystemExit(f"CDC PDF is missing: {CDC_PATH}")
    before = CDC_PATH.read_bytes()
    result = process_document(str(CDC_PATH))
    if CDC_PATH.read_bytes() != before:
        raise SystemExit("CDC PDF bytes changed.")
    destination = ROOT / "tests" / "ai" / "real_cdc_chunked.json"
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "sha256": hashlib.sha256(before).hexdigest(),
        "document_type": result["document_type"],
        "processing_status": result["processing_status"],
        "ocr_pages": result["ocr"]["page_count"],
        "extracted_text_chars": len(result["extracted_text"]),
        "classification": result.get("classification"),
        "extracted_data": result["extracted_data"],
        "errors": result["errors"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
