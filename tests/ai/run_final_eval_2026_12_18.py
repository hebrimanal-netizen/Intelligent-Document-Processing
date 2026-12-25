"""Final evaluation for 2026-12-18.

Tesseract is executed on project-generated fixtures only.
EasyOCR, PaddleOCR, Qwen, Llama, Donut, and Mistral are not loaded here.
Classification and field scores are recomputed from stored proof JSON.
They are not a new model run. FUNSD is not rescored.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from ai_engine.evaluation.metrics import cer, field_scores, wer
from ai_engine.ocr.tesseract_engine import TesseractEngine
from ai_engine.preprocessing.preprocessing_service import prepare_document
from ai_engine.system_probe import ram_snapshot
from generated_fixtures import ADMINISTRATIVE_LINES, CONTRACT_LINES, FORM_LINES, FRENCH_NOTE_LINES
from sample_invoice import SAMPLE_LINES

OUT_OCR = Path(r"F:\idp-data\results\ocr_tesseract_synthetic_2026-12-18.json")
OUT_STORED = Path(r"F:\idp-data\results\scores_from_stored_proofs_2026-12-18.json")
FIXTURES = Path(__file__).resolve().parent / "fixtures"

CASES = (
    ("sample_invoice.pdf", "synthetic_fixture", "\n".join(SAMPLE_LINES)),
    ("generated_contract.pdf", "synthetic_fixture", "\n".join(CONTRACT_LINES)),
    ("generated_form.pdf", "synthetic_fixture", "\n".join(FORM_LINES)),
    ("generated_administrative.pdf", "synthetic_fixture", "\n".join(ADMINISTRATIVE_LINES)),
    ("generated_french_note.pdf", "synthetic_fixture", "\n".join(FRENCH_NOTE_LINES)),
    ("blank_document.pdf", "synthetic_fixture", ""),
)


def normalize(text: str) -> str:
    return " ".join(text.split())


def mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def run_tesseract() -> dict:
    ram = ram_snapshot()
    engine = TesseractEngine()
    available, detail = engine.is_available()
    rows = []
    if not available:
        return {
            "date": "2026-12-18",
            "engine": "tesseract",
            "executed": False,
            "reason": detail,
            "ram": ram,
            "samples": [],
        }
    for name, kind, gold in CASES:
        path = FIXTURES / name
        started = time.perf_counter()
        error = None
        hypothesis = ""
        try:
            prepared = prepare_document(str(path))
            pages = [engine.extract_page(page.image_rgb, page.page_number) for page in prepared.pages]
            hypothesis = "\n\n".join(page.text for page in pages if page.text.strip())
        except Exception as exc:
            error = str(exc)
        elapsed = time.perf_counter() - started
        raw_cer = cer(gold, hypothesis) if gold else (0.0 if hypothesis == "" else None)
        raw_wer = wer(gold, hypothesis) if gold else (0.0 if hypothesis == "" else None)
        norm_cer = cer(normalize(gold), normalize(hypothesis)) if gold else (0.0 if not hypothesis.strip() else None)
        norm_wer = wer(normalize(gold), normalize(hypothesis)) if gold else (0.0 if not hypothesis.strip() else None)
        rows.append(
            {
                "file": name,
                "kind": kind,
                "gold": gold,
                "hypothesis": hypothesis,
                "error": error,
                "seconds": round(elapsed, 3),
                "cer_raw": raw_cer,
                "wer_raw": raw_wer,
                "cer_whitespace_normalized": norm_cer,
                "wer_whitespace_normalized": norm_wer,
            }
        )
    scored = [row for row in rows if row["gold"] and row["error"] is None and row["wer_whitespace_normalized"] is not None]
    return {
        "date": "2026-12-18",
        "engine": "tesseract",
        "tesseract_cmd": r"F:\Tesseract-OCR\tesseract.exe",
        "language": "eng",
        "executed": all(row["error"] is None for row in rows),
        "scope": "Six project-generated fixtures. Not SROIE, CORD, FUNSD, or a real invoice corpus.",
        "normalization": "whitespace_normalized collapses any whitespace to single spaces before CER and WER. Raw scores keep the engine line breaks.",
        "ram": ram,
        "sample_count_scored": len(scored),
        "mean_cer_whitespace_normalized": mean([row["cer_whitespace_normalized"] for row in scored]),
        "mean_wer_whitespace_normalized": mean([row["wer_whitespace_normalized"] for row in scored]),
        "mean_seconds": mean([row["seconds"] for row in rows if row["error"] is None]),
        "samples": rows,
        "not_run": {
            "easyocr": "Not loaded. Free RAM was below a safe margin for the default neural OCR.",
            "paddleocr": "Not loaded. The Paddle gate is 3500 MB.",
            "funsd": "Not rescored. Prior EasyOCR score remains CER 0.5569094704946305 and WER 0.7694541964481126.",
        },
    }


def load_proof(name: str) -> dict:
    path = Path(__file__).resolve().parent / name
    return json.loads(path.read_text(encoding="utf-8"))


def classification_block() -> dict:
    items = (
        ("real_invoice_after_classifier.json", "invoice", "synthetic_fixture"),
        ("real_generated_contract_after_classifier.json", "contract", "synthetic_fixture"),
        ("real_generated_form_after_classifier.json", "form", "synthetic_fixture"),
        ("real_generated_administrative_after_classifier.json", "administrative", "synthetic_fixture"),
        ("real_empty_document.json", "unknown", "synthetic_fixture"),
        ("real_unknown_mention_memo.json", "unknown", "synthetic_fixture"),
        ("real_cdc_not_invoice.json", "unknown", "real_document"),
    )
    rows = []
    for filename, gold, kind in items:
        payload = load_proof(filename)
        predicted = payload.get("document_type")
        rows.append(
            {
                "proof": filename,
                "kind": kind,
                "gold": gold,
                "predicted": predicted,
                "match": predicted == gold,
            }
        )
    labels = ("invoice", "contract", "form", "administrative", "unknown")
    per_label = {}
    for label in labels:
        tp = sum(1 for row in rows if row["gold"] == label and row["predicted"] == label)
        fp = sum(1 for row in rows if row["gold"] != label and row["predicted"] == label)
        fn = sum(1 for row in rows if row["gold"] == label and row["predicted"] != label)
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        f1 = None if precision is None or recall is None or precision + recall == 0 else 2 * precision * recall / (precision + recall)
        per_label[label] = {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}
    correct = sum(1 for row in rows if row["match"])
    return {
        "source": "stored proof JSON, not a new classifier run",
        "sample_count": len(rows),
        "accuracy": correct / len(rows),
        "correct": correct,
        "per_label": per_label,
        "rows": rows,
        "limit": "Six synthetic fixtures and one real cahier des charges. This is not a public classification benchmark.",
    }


def extraction_block() -> dict:
    specs = (
        (
            "real_invoice_after_classifier.json",
            {
                "supplier": "ACME SA",
                "invoice_number": "FAC-001",
                "invoice_date": "2026-12-05",
                "due_date": None,
                "total_before_tax": 10000,
                "tax_amount": 2000,
                "total_including_tax": 12000,
                "currency": "EUR",
            },
        ),
        (
            "real_generated_contract_after_classifier.json",
            {
                "contract_title": "Service Agreement",
                "parties": ["ACME SA", "Northwind Ltd"],
                "contract_reference": "CTR-2026-14",
                "start_date": "2026-01-01",
                "end_date": "2026-12-31",
                "important_information": "Either party may end the agreement with thirty days notice.",
            },
        ),
        (
            "real_generated_form_after_classifier.json",
            {
                "form_type": "Leave Request",
                "field_names": ["Employee name", "Department"],
                "field_values": ["Ada Lovelace", "Research"],
                "important_information": "Submit this form before the leave starts.",
            },
        ),
        (
            "real_generated_administrative_after_classifier.json",
            {
                "document_category": "Residence Certificate",
                "reference": "ADM-7781",
                "date": "2026-03-15",
                "issuing_organization": "City Hall",
                "important_information": "This certificate confirms the registered address.",
            },
        ),
    )
    rows = []
    for filename, gold in specs:
        payload = load_proof(filename)
        predicted = payload.get("extracted_data") or {}
        scores = field_scores(predicted, gold, tuple(gold))
        mismatches = [field for field in gold if predicted.get(field) != gold[field]]
        rows.append({"proof": filename, "scores": scores, "mismatches": mismatches, "predicted": predicted, "gold": gold})
    return {
        "source": "stored proof JSON, not a new extraction run",
        "metric": "exact match per field, then precision recall F1 as defined in ai_engine.evaluation.metrics.field_scores",
        "rows": rows,
        "limit": "Four synthetic fixtures. Not a corpus score.",
    }


def main() -> None:
    ocr = run_tesseract()
    stored = {
        "date": "2026-12-18",
        "classification": classification_block(),
        "extraction": extraction_block(),
        "funsd_easyocr_prior": {
            "file": "tests/ai/funsd_test50_original_pixels.json",
            "cer": 0.5569094704946305,
            "wer": 0.7694541964481126,
            "rescored_today": False,
            "kind": "public_dataset_funsd_test_50",
        },
    }
    OUT_OCR.write_text(json.dumps(ocr, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_STORED.write_text(json.dumps(stored, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OCR_EXECUTED={ocr.get('executed')} MEAN_WER={ocr.get('mean_wer_whitespace_normalized')} OUT={OUT_OCR}")
    print(f"CLASS_ACCURACY={stored['classification']['accuracy']} OUT={OUT_STORED}")


if __name__ == "__main__":
    main()
