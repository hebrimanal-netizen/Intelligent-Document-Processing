"""Real preprocessing tests. No OCR result is simulated."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.preprocessing.preprocessing_service import prepare_document
from tests.ai.sample_invoice import create_sample_invoice


def test_pdf_preprocessing_keeps_the_source_file(tmp_path: Path) -> None:
    pdf_path = create_sample_invoice(tmp_path / "sample_invoice.pdf")
    before = pdf_path.read_bytes()
    prepared = prepare_document(str(pdf_path))
    assert pdf_path.read_bytes() == before
    assert prepared.suffix == ".pdf"
    assert len(prepared.pages) == 1
    page = prepared.pages[0]
    assert page.page_number == 1
    assert isinstance(page.image_rgb, np.ndarray)
    assert page.image_rgb.ndim == 3
    assert page.image_rgb.shape[2] == 3
    assert page.width > 0 and page.height > 0


def test_png_preprocessing_keeps_the_source_file(tmp_path: Path) -> None:
    image_path = tmp_path / "note.png"
    image = Image.new("RGB", (640, 200), "white")
    image.save(image_path)
    before = image_path.read_bytes()
    prepared = prepare_document(str(image_path))
    assert image_path.read_bytes() == before
    assert len(prepared.pages) == 1
    assert prepared.pages[0].image_rgb.shape[0] > 0
