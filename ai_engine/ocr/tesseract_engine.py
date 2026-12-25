"""Tesseract engine. This project does not install the binary and does not change PATH.

The known install directory is F:\\Tesseract-OCR. If the executable is absent, no text is produced.
The default pipeline engine remains EasyOCR.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np

from ai_engine.ocr.ocr_result import OCRLine, OCRPage


class TesseractUnavailable(RuntimeError):
    """Raised when Tesseract is selected but cannot run."""


def find_tesseract_binary() -> Path | None:
    """Return the F: binary only. A copy under C: or the user profile is not selected."""
    preferred = Path(r"F:\Tesseract-OCR\tesseract.exe")
    if preferred.is_file():
        return preferred
    found = shutil.which("tesseract")
    if not found:
        return None
    candidate = Path(found)
    try:
        on_f = candidate.resolve(strict=False).drive.upper() == "F:"
    except OSError:
        return None
    if on_f and candidate.is_file():
        return candidate
    return None


class TesseractEngine:
    name = "tesseract"

    def is_available(self) -> tuple[bool, str]:
        binary = find_tesseract_binary()
        if binary is None:
            return (
                False,
                "Tesseract binary was not found on PATH or in the usual Windows install paths. "
                "The binary was not installed and the engine was not executed.",
            )
        return True, f"Tesseract binary found at {binary}."

    def extract_page(self, image_rgb: np.ndarray, page_number: int) -> OCRPage:
        available, detail = self.is_available()
        if not available:
            raise TesseractUnavailable(detail)
        binary = find_tesseract_binary()
        if binary is None:
            raise TesseractUnavailable(detail)
        import pytesseract
        from PIL import Image

        pytesseract.pytesseract.tesseract_cmd = str(binary)
        image = Image.fromarray(image_rgb)
        data = pytesseract.image_to_data(image, lang="eng", output_type=pytesseract.Output.DICT)
        height, width = image_rgb.shape[:2]
        lines: list[OCRLine] = []
        count = len(data.get("text", []))
        for index in range(count):
            text = str(data["text"][index]).strip()
            if not text:
                continue
            try:
                confidence = float(data["conf"][index])
            except (TypeError, ValueError):
                confidence = 0.0
            if confidence < 0:
                continue
            left = float(data["left"][index])
            top = float(data["top"][index])
            box_width = float(data["width"][index])
            box_height = float(data["height"][index])
            bbox = [
                [left, top],
                [left + box_width, top],
                [left + box_width, top + box_height],
                [left, top + box_height],
            ]
            lines.append(OCRLine(text=text, confidence=confidence / 100.0, bbox=bbox))
        return OCRPage(page_number=page_number, width=width, height=height, lines=lines)

    def close(self) -> None:
        return None
