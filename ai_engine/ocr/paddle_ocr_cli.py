"""PaddleOCR entry point for the dedicated paddle interpreter.

The backend interpreter does not import paddle or paddleocr. This module is
started only by PaddleOCREngine. It writes one JSON object and invents no text.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WEIGHTS = {
    "det": Path(r"F:\Intelligent-Document-Processing\models\paddleocr\det\en_PP-OCRv3_det_infer"),
    "rec": Path(r"F:\Intelligent-Document-Processing\models\paddleocr\rec\en_PP-OCRv4_rec_infer"),
    "cls": Path(r"F:\Intelligent-Document-Processing\models\paddleocr\cls\ch_ppocr_mobile_v2.0_cls_infer"),
}


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(json.dumps({"executed": False, "reason": "Expected image_path and out_json."}))
        return 2
    image_path = Path(argv[1])
    out_path = Path(argv[2])
    payload: dict = {"executed": False, "engine": "paddleocr", "lines": [], "reason": None}
    missing = [
        name
        for name, directory in WEIGHTS.items()
        if not (directory / "inference.pdmodel").is_file() or not (directory / "inference.pdiparams").is_file()
    ]
    if missing:
        payload["reason"] = f"PaddleOCR weights incomplete: {', '.join(missing)}. No text was generated."
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1
    if not image_path.is_file():
        payload["reason"] = "PaddleOCR received no image. No text was generated."
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1
    try:
        import numpy as np
        from PIL import Image
        from paddleocr import PaddleOCR

        image = Image.open(image_path).convert("RGB")
        rgb = np.asarray(image)
        height, width = rgb.shape[:2]
        engine = PaddleOCR(
            use_angle_cls=True,
            lang="en",
            ocr_version="PP-OCRv4",
            use_gpu=False,
            show_log=False,
            det_model_dir=str(WEIGHTS["det"]),
            rec_model_dir=str(WEIGHTS["rec"]),
            cls_model_dir=str(WEIGHTS["cls"]),
        )
        raw = engine.ocr(np.ascontiguousarray(rgb[:, :, ::-1]), cls=True)
        lines = []
        lines_raw = raw[0] if isinstance(raw, list) and raw and isinstance(raw[0], list) else []
        for item in lines_raw:
            if not item or len(item) < 2:
                continue
            bbox, content = item[0], item[1]
            text = str(content[0]).strip() if content else ""
            confidence = float(content[1]) if content and len(content) > 1 else 0.0
            if not text:
                continue
            lines.append(
                {
                    "text": text,
                    "confidence": confidence,
                    "bbox": [[float(point[0]), float(point[1])] for point in bbox],
                }
            )
        payload.update(
            {
                "executed": True,
                "width": int(width),
                "height": int(height),
                "lines": lines,
                "reason": None if lines else "PaddleOCR returned no readable text.",
            }
        )
    except Exception as exc:
        payload["reason"] = f"{type(exc).__name__}: {exc}"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if payload.get("executed") else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
