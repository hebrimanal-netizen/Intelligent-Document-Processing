"""Frozen LayoutLMv3 encoder plus a saved logistic head. Not a fine-tune."""

from __future__ import annotations

import gc
import json
import os
import sys
from pathlib import Path

os.environ["HF_HOME"] = r"F:\IDP_Models\LayoutLMv3\cache"
os.environ["HUGGINGFACE_HUB_CACHE"] = r"F:\IDP_Models\LayoutLMv3\cache\hub"
os.environ["TRANSFORMERS_CACHE"] = r"F:\IDP_Models\LayoutLMv3\cache"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

MODEL = Path(r"F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlmv3-base")
HEAD = Path(r"F:\IDP_Models\LayoutLMv3\outputs\layoutlmv3_mean_logreg_recompute.joblib")
TESSERACT = Path(r"F:\Tesseract-OCR\tesseract.exe")


def _boxes(image):
    import pytesseract

    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT)
    os.environ["TESSDATA_PREFIX"] = r"F:\Tesseract-OCR\tessdata"
    ocr = pytesseract.image_to_data(image, lang="eng", output_type=pytesseract.Output.DICT)
    words, boxes = [], []
    width, height = image.size
    for token, conf, x, y, w, h in zip(
        ocr["text"], ocr["conf"], ocr["left"], ocr["top"], ocr["width"], ocr["height"]
    ):
        token = str(token or "").strip()
        try:
            conf_v = float(conf)
        except Exception:
            conf_v = -1
        if not token or conf_v < 0:
            continue
        words.append(token)
        boxes.append(
            [
                max(0, min(1000, int(1000 * x / width))),
                max(0, min(1000, int(1000 * y / height))),
                max(0, min(1000, int(1000 * (x + w) / width))),
                max(0, min(1000, int(1000 * (y + h) / height))),
            ]
        )
    if not words:
        words, boxes = ["empty"], [[0, 0, 0, 0]]
    return words, boxes, " ".join(words)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(json.dumps({"executed": False, "reason": "Expected image_path and out_json."}))
        return 2
    image_path = Path(argv[1])
    out_path = Path(argv[2])
    payload = {
        "executed": False,
        "fine_tune": False,
        "encoder_frozen": True,
        "replaces_tfidf": False,
        "reason": None,
    }
    if not MODEL.joinpath("config.json").is_file() or not HEAD.is_file():
        payload["reason"] = "LayoutLMv3 weights or saved head are missing. No class was invented."
        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return 1
    try:
        import joblib
        import torch
        from PIL import Image
        from transformers import LayoutLMv3Model, LayoutLMv3Processor

        image = Image.open(image_path).convert("RGB")
        words, boxes, text = _boxes(image)
        processor = LayoutLMv3Processor.from_pretrained(str(MODEL), apply_ocr=False, local_files_only=True)
        model = LayoutLMv3Model.from_pretrained(str(MODEL), local_files_only=True)
        model.eval()
        encoded = processor(
            image,
            words,
            boxes=boxes,
            return_tensors="pt",
            truncation=True,
            padding="max_length",
            max_length=512,
        )
        with torch.no_grad():
            hidden = model(**encoded).last_hidden_state
        vector = hidden.mean(dim=1).squeeze(0).cpu().numpy().reshape(1, -1)
        bundle = joblib.load(HEAD)
        clf = bundle["clf"]
        predicted = str(clf.predict(vector)[0])
        proba = {str(label): float(score) for label, score in zip(clf.classes_, clf.predict_proba(vector)[0])}
        payload.update(
            {
                "executed": True,
                "predicted": predicted,
                "probabilities": proba,
                "ocr_excerpt": text[:240],
                "pooling": bundle.get("pooling") or "mean",
                "head_labels": list(bundle.get("labels") or clf.classes_),
                "reason": (
                    "Frozen LayoutLMv3 encoder with a logistic head. "
                    "This is not a fine-tune and it does not replace production TF-IDF."
                ),
            }
        )
        del model, processor, hidden
        gc.collect()
    except Exception as exc:
        payload["reason"] = f"{type(exc).__name__}: {exc}"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if payload.get("executed") else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
