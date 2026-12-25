"""Create a real one-page invoice PDF. The file contains visible text, not a fake OCR result."""

from __future__ import annotations

from pathlib import Path


SAMPLE_LINES = (
    "INVOICE",
    "Supplier: ACME SA",
    "Invoice number: FAC-001",
    "Invoice date: 2026-12-05",
    "Total before tax: 10000",
    "Tax amount: 2000",
    "Total including tax: 12000",
    "Currency: EUR",
)


def create_sample_invoice(path: Path) -> Path:
    import pymupdf

    path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open()
    try:
        page = document.new_page(width=595, height=842)
        y = 90
        for index, line in enumerate(SAMPLE_LINES):
            page.insert_text((72, y), line, fontsize=28 if index == 0 else 18, fontname="helv")
            y += 48
        document.save(path)
    finally:
        document.close()
    return path


if __name__ == "__main__":
    destination = Path(__file__).resolve().parent / "fixtures" / "sample_invoice.pdf"
    create_sample_invoice(destination)
    print(destination)
