"""Compare Tesseract and EasyOCR on two existing fixtures. No model download."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pymupdf
import pytesseract
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.ocr.easyocr_engine import EasyOCREngine

TESSERACT_EXE = r"F:\Tesseract-OCR\tesseract.exe"
INVOICE = ROOT / "tests" / "ai" / "fixtures" / "sample_invoice.pdf"
FRENCH = ROOT / "tests" / "ai" / "fixtures" / "generated_french_note.pdf"
DESTINATION = ROOT / "tests" / "ai" / "tesseract_ocr_compare.json"


def render_page(path: Path) -> np.ndarray:
    document = pymupdf.open(path)
    try:
        pixmap = document.load_page(0).get_pixmap(dpi=160, alpha=False)
        image = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(pixmap.height, pixmap.width, pixmap.n)
        return np.array(image)
    finally:
        document.close()


def tesseract_text(image: np.ndarray, lang: str) -> str:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE
    return pytesseract.image_to_string(Image.fromarray(image), lang=lang)


def easyocr_text(image: np.ndarray, languages: tuple[str, ...]) -> str:
    engine = EasyOCREngine(languages=languages, download_enabled=False)
    try:
        page = engine.extract_page(image, 1)
        return "\n".join(line.text for line in page.lines)
    finally:
        engine.close()


def main() -> None:
    if pytesseract.__version__ != "0.3.13":
        raise SystemExit(f"Unexpected pytesseract version: {pytesseract.__version__}")
    samples = [
        ("english_invoice", INVOICE, "eng", ("en",)),
        ("french_note", FRENCH, "fra", ("fr",)),
    ]
    results = []
    for name, path, tess_lang, easy_langs in samples:
        if not path.is_file():
            raise SystemExit(f"Missing fixture: {path}")
        image = render_page(path)
        results.append(
            {
                "name": name,
                "source": str(path),
                "tesseract_lang": tess_lang,
                "tesseract_text": tesseract_text(image, tess_lang),
                "easyocr_languages": list(easy_langs),
                "easyocr_text": easyocr_text(image, easy_langs),
            }
        )
    payload = {
        "tesseract_cmd": TESSERACT_EXE,
        "pytesseract": pytesseract.__version__,
        "samples": results,
    }
    DESTINATION.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
