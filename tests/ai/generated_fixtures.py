"""Project-generated PDFs. These files are not SROIE, FUNSD, CORD, or RVL-CDIP."""

from __future__ import annotations

from pathlib import Path


CONTRACT_LINES = (
    "PROJECT-GENERATED FIXTURE",
    "NOT A PUBLIC DATASET",
    "CONTRACT",
    "Contract title: Service Agreement",
    "Parties: ACME SA",
    "Parties: Northwind Ltd",
    "Contract reference: CTR-2026-14",
    "Start date: 2026-01-01",
    "End date: 2026-12-31",
    "Either party may end the agreement with thirty days notice.",
)

FORM_LINES = (
    "PROJECT-GENERATED FIXTURE",
    "NOT A PUBLIC DATASET",
    "FORM",
    "Form type: Leave Request",
    "Field name: Employee name",
    "Field value: Ada Lovelace",
    "Field name: Department",
    "Field value: Research",
    "Submit this form before the leave starts.",
)

ADMINISTRATIVE_LINES = (
    "PROJECT-GENERATED FIXTURE",
    "NOT A PUBLIC DATASET",
    "ADMINISTRATIVE DOCUMENT",
    "Document category: Residence Certificate",
    "Reference: ADM-7781",
    "Date: 2026-03-15",
    "Issuing organization: City Hall",
    "This certificate confirms the registered address.",
)


FRENCH_NOTE_LINES = (
    "PROJECT-GENERATED FIXTURE",
    "NOT A PUBLIC DATASET",
    "NOTE FRANÇAISE",
    "Client: Société Générale",
    "Date: 2026-12-07",
    "Montant: 1234,50 EUR",
    "Objet: réception du matériel déjà livré.",
)


def create_generated_pdf(path: Path, lines: tuple[str, ...]) -> Path:
    import pymupdf

    path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open()
    try:
        page = document.new_page(width=595, height=842)
        y = 72
        for index, line in enumerate(lines):
            size = 22 if index < 3 else 16
            page.insert_text((48, y), line, fontsize=size, fontname="helv")
            y += 36
        document.save(path)
    finally:
        document.close()
    return path


def create_french_note(path: Path) -> Path:
    """Write a one-page French note with accents, a date, and an amount.

    The font is Arial so the accents are in the PDF. This file is not a public dataset.
    """
    import pymupdf

    font_path = Path(r"C:\Windows\Fonts\arial.ttf")
    if not font_path.is_file():
        raise FileNotFoundError(f"Arial is required to embed French accents: {font_path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open()
    try:
        page = document.new_page(width=595, height=842)
        y = 72
        for index, line in enumerate(FRENCH_NOTE_LINES):
            page.insert_text((48, y), line, fontsize=22 if index < 3 else 16, fontfile=str(font_path))
            y += 36
        document.save(path)
    finally:
        document.close()
    return path


def render_pdf_page_to_png(pdf_path: Path, png_path: Path) -> Path:
    """Rasterize a PDF page. The PNG is a render of that PDF, not a photograph."""
    import pymupdf

    png_path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open(pdf_path)
    try:
        pixmap = document.load_page(0).get_pixmap(dpi=160, alpha=False)
        pixmap.save(png_path)
    finally:
        document.close()
    return png_path
