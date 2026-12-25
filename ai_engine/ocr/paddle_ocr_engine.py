"""Optional PaddleOCR adapter.

EasyOCR stays the default. This module does not import paddleocr when it is
loaded. If the package is absent from the backend interpreter, extract_page
starts the dedicated F:\\idp-envs\\paddle interpreter. A missing package and a
missing dedicated interpreter raise PaddleOCRUnavailable. No text is invented.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

import numpy as np

from ai_engine.ocr.ocr_result import OCRLine, OCRPage
from ai_engine.system_probe import PADDLE_MIN_FREE_BYTES, model_load_block


class PaddleOCRUnavailable(RuntimeError):
    """Raised when PaddleOCR is selected but cannot run."""


PADDLE_PYTHON = Path(r"F:\idp-envs\paddle\Scripts\python.exe")
PADDLE_CLI = Path(__file__).resolve().parent / "paddle_ocr_cli.py"
PADDLE_WEIGHTS = {
    "det": Path(r"F:\Intelligent-Document-Processing\models\paddleocr\det\en_PP-OCRv3_det_infer"),
    "rec": Path(r"F:\Intelligent-Document-Processing\models\paddleocr\rec\en_PP-OCRv4_rec_infer"),
    "cls": Path(r"F:\Intelligent-Document-Processing\models\paddleocr\cls\ch_ppocr_mobile_v2.0_cls_infer"),
}


def _weights_on_f() -> tuple[bool, str]:
    missing = [
        name
        for name, directory in PADDLE_WEIGHTS.items()
        if directory.drive.upper() != "F:"
        or not (directory / "inference.pdmodel").is_file()
        or not (directory / "inference.pdiparams").is_file()
    ]
    if missing:
        return (
            False,
            "PaddleOCR weights on F:\\Intelligent-Document-Processing\\models\\paddleocr are incomplete "
            f"({', '.join(missing)}). No model was downloaded and no text was generated.",
        )
    return True, "PaddleOCR weights were found on F:."


def _temp_dir() -> Path:
    configured = os.getenv("IDP_TEMP_DIR", "").strip()
    candidates = [Path(configured)] if configured else []
    candidates.extend([Path(r"D:\IDP-Backup\tmp"), Path(r"C:\Users\info\Intelligent-Document-Processing\var\idp-tmp")])
    for candidate in candidates:
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            return candidate
        except OSError:
            continue
    return Path.cwd()


class PaddleOCREngine:
    name = "paddleocr"

    def is_available(self) -> tuple[bool, str]:
        ready, detail = _weights_on_f()
        if not ready:
            return False, detail
        if importlib.util.find_spec("paddleocr") is not None:
            return True, "The paddleocr package is installed and local weights are on F:."
        if PADDLE_PYTHON.is_file() and PADDLE_CLI.is_file():
            return True, (
                "PaddleOCR runs in the dedicated interpreter F:\\idp-envs\\paddle. "
                "The backend interpreter does not import paddleocr."
            )
        return (
            False,
            "PaddleOCR is not installed in this Python interpreter. "
            "No text was generated.",
        )

    def extract_page(self, image_rgb: np.ndarray, page_number: int) -> OCRPage:
        available, detail = self.is_available()
        if not available:
            raise PaddleOCRUnavailable(detail)
        blocked = model_load_block("PaddleOCR", PADDLE_MIN_FREE_BYTES)
        if blocked:
            raise PaddleOCRUnavailable(blocked)
        ready, weight_detail = _weights_on_f()
        if not ready:
            raise PaddleOCRUnavailable(weight_detail)
        if importlib.util.find_spec("paddleocr") is not None:
            return self._extract_inprocess(image_rgb, page_number)
        return self._extract_subprocess(image_rgb, page_number)

    def _extract_inprocess(self, image_rgb: np.ndarray, page_number: int) -> OCRPage:
        from paddleocr import PaddleOCR

        height, width = image_rgb.shape[:2]
        engine = PaddleOCR(
            use_angle_cls=True,
            lang="en",
            ocr_version="PP-OCRv4",
            use_gpu=False,
            show_log=False,
            det_model_dir=str(PADDLE_WEIGHTS["det"]),
            rec_model_dir=str(PADDLE_WEIGHTS["rec"]),
            cls_model_dir=str(PADDLE_WEIGHTS["cls"]),
        )
        image_bgr = np.ascontiguousarray(image_rgb[:, :, ::-1])
        raw = engine.ocr(image_bgr, cls=True)
        return parse_paddle_output(raw, page_number, width, height)

    def _extract_subprocess(self, image_rgb: np.ndarray, page_number: int) -> OCRPage:
        from PIL import Image

        height, width = image_rgb.shape[:2]
        token = uuid.uuid4().hex
        temp = _temp_dir()
        image_path = temp / f"paddle_{token}.png"
        out_path = temp / f"paddle_{token}.json"
        Image.fromarray(np.asarray(image_rgb)).convert("RGB").save(image_path)
        try:
            completed = subprocess.run(
                [str(PADDLE_PYTHON), str(PADDLE_CLI), str(image_path), str(out_path)],
                check=False,
                capture_output=True,
                text=True,
                timeout=180,
            )
        except Exception as exc:
            raise PaddleOCRUnavailable(f"PaddleOCR process failed: {exc}. No text was generated.") from exc
        if not out_path.is_file():
            detail = (completed.stderr or completed.stdout or "no output").strip()
            raise PaddleOCRUnavailable(f"PaddleOCR wrote no JSON. {detail[:400]} No text was generated.")
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        image_path.unlink(missing_ok=True)
        out_path.unlink(missing_ok=True)
        if not payload.get("executed"):
            raise PaddleOCRUnavailable(str(payload.get("reason") or "PaddleOCR failed. No text was generated."))
        lines = []
        for item in payload.get("lines") or []:
            text = str(item.get("text") or "").strip()
            if not text:
                continue
            lines.append(
                OCRLine(
                    text=text,
                    confidence=float(item.get("confidence") or 0.0),
                    bbox=item.get("bbox") or [],
                )
            )
        return OCRPage(page_number=page_number, width=width, height=height, lines=lines)

    def close(self) -> None:
        return None


def parse_paddle_output(raw: Any, page_number: int, width: int, height: int) -> OCRPage:
    """Convert a PaddleOCR 2.x result into OCRPage. Used when the package is present."""
    lines_raw: list[Any] = []
    if isinstance(raw, list) and raw:
        first = raw[0]
        if isinstance(first, list):
            lines_raw = first
    parsed: list[OCRLine] = []
    for item in lines_raw:
        if not item or len(item) < 2:
            continue
        bbox, content = item[0], item[1]
        text = str(content[0]).strip() if content else ""
        confidence = float(content[1]) if content and len(content) > 1 else 0.0
        if not text:
            continue
        points = [[float(point[0]), float(point[1])] for point in bbox]
        parsed.append(OCRLine(text=text, confidence=confidence, bbox=points))
    return OCRPage(page_number=page_number, width=width, height=height, lines=parsed)
