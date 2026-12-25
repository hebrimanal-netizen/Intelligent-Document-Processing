"""English and Latin EasyOCR on the CDC PDF, then one 11-page process_document.

Does not modify the PDF. Does not overwrite tests/ai/real_cdc.json.
Latin weights must already be on disk. download_enabled stays false.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.ocr.french_compare import compare_pdf_languages
from ai_engine.pipeline import process_document

CDC_PATH = Path(r"C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf")


def main() -> None:
    if not CDC_PATH.is_file():
        raise SystemExit(f"CDC PDF is missing: {CDC_PATH}")
    before = CDC_PATH.read_bytes()
    before_sha = hashlib.sha256(before).hexdigest()
    comparison = compare_pdf_languages(str(CDC_PATH))
    if CDC_PATH.read_bytes() != before:
        raise SystemExit("CDC PDF bytes changed during OCR.")
    out_dir = ROOT / "tests" / "ai"
    (out_dir / "cdc_ocr_english.txt").write_text(comparison["english"]["text"], encoding="utf-8")
    (out_dir / "cdc_ocr_french_latin.txt").write_text(comparison["french_latin"]["text"], encoding="utf-8")
    summary = {
        "source": str(CDC_PATH),
        "sha256_before": before_sha,
        "sha256_after_ocr": hashlib.sha256(CDC_PATH.read_bytes()).hexdigest(),
        "bytes_unchanged": True,
        "english_pages": comparison["english"]["pages"],
        "french_pages": [
            {"page_number": page["page_number"], "line_count": page["line_count"], "char_count": len(page["text"])}
            for page in comparison["french_latin"]["pages"]
        ],
        "english_char_count": len(comparison["english"]["text"]),
        "french_char_count": len(comparison["french_latin"]["text"]),
        "latin_weight": comparison["latin_weight"],
        "note": comparison["note"],
        "full_texts": {
            "english": "tests/ai/cdc_ocr_english.txt",
            "french_latin": "tests/ai/cdc_ocr_french_latin.txt",
        },
    }
    (out_dir / "cdc_ocr_compare.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    result = process_document(str(CDC_PATH))
    if CDC_PATH.read_bytes() != before:
        raise SystemExit("CDC PDF bytes changed during process_document.")
    (out_dir / "real_cdc_11pages.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "ocr_pages_en": len(comparison["english"]["pages"]),
                "ocr_pages_fr": len(comparison["french_latin"]["pages"]),
                "en_chars": summary["english_char_count"],
                "fr_chars": summary["french_char_count"],
                "document_type": result["document_type"],
                "processing_status": result["processing_status"],
                "extracted_text_chars": len(result["extracted_text"]),
                "ocr_pages": result["ocr"]["page_count"],
                "errors": result["errors"],
                "extracted_data": result["extracted_data"],
                "classification": result.get("classification"),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
