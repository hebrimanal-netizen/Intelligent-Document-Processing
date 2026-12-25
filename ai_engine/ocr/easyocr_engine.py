"""EasyOCR engine. Recognition weights are loaded from EASYOCR_MODEL_DIR."""

from __future__ import annotations

import gc
import importlib.util
import logging
import os

import numpy as np

from ai_engine.config import settings
from ai_engine.ocr.ocr_result import OCRLine, OCRPage

logger = logging.getLogger(__name__)


class EasyOCREngine:
    name = "easyocr"

    def __init__(self, languages: tuple[str, ...] | None = None, download_enabled: bool = True) -> None:
        self._reader = None
        self._languages = languages if languages is not None else settings.easyocr_languages
        self._download_enabled = download_enabled

    def is_available(self) -> tuple[bool, str]:
        if importlib.util.find_spec("easyocr") is None:
            return False, "The easyocr package is not installed."
        return True, "The easyocr package is installed."

    def extract_page(self, image_rgb: np.ndarray, page_number: int) -> OCRPage:
        available, detail = self.is_available()
        if not available:
            raise RuntimeError(detail)
        height, width = image_rgb.shape[:2]
        reader = self._get_reader()
        image_bgr = image_rgb[:, :, ::-1]
        raw_lines = reader.readtext(np.ascontiguousarray(image_bgr), detail=1, paragraph=False)
        lines = [_to_line(item) for item in raw_lines]
        lines = [line for line in lines if line.text.strip()]
        lines.sort(key=lambda line: (min(point[1] for point in line.bbox), min(point[0] for point in line.bbox)))
        logger.info("EasyOCR page %s produced %s line(s)", page_number, len(lines))
        return OCRPage(page_number=page_number, width=width, height=height, lines=lines)

    def close(self) -> None:
        self._reader = None
        gc.collect()

    def _get_reader(self):
        if self._reader is not None:
            return self._reader
        os.environ.setdefault("OMP_NUM_THREADS", "2")
        model_dir = settings.easyocr_model_dir
        try:
            on_f = model_dir.expanduser().resolve(strict=False).drive.upper() == "F:"
        except OSError:
            on_f = False
        if not on_f:
            raise RuntimeError(
                f"EasyOCR model directory {model_dir} is not on F:. "
                "The reader was not started and no text was invented."
            )
        user_network = model_dir / "user_network"
        import easyocr

        if not model_dir.is_dir():
            raise RuntimeError(
                f"EasyOCR model directory {model_dir} is missing. "
                "The reader was not started and no text was invented."
            )
        logger.info("Loading EasyOCR languages=%s model_dir=%s", self._languages, model_dir)
        self._reader = easyocr.Reader(
            list(self._languages),
            gpu=False,
            model_storage_directory=str(model_dir),
            user_network_directory=str(user_network),
            download_enabled=self._download_enabled,
            verbose=False,
        )
        return self._reader


def _to_line(item: object) -> OCRLine:
    bbox, text, confidence = item  # type: ignore[misc]
    points = [[float(point[0]), float(point[1])] for point in bbox]
    return OCRLine(text=str(text).strip(), confidence=float(confidence), bbox=points)
