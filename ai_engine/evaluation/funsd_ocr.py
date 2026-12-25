"""CER and WER for a named FUNSD test subset. The full dataset is not scored."""

from __future__ import annotations

import gc
from pathlib import Path

import numpy as np

from ai_engine.datasets.funsd import FUNSD_TEST_OCR_SUBSET, default_funsd_root, load_document
from ai_engine.evaluation.metrics import cer, wer
from ai_engine.ocr.easyocr_engine import EasyOCREngine
from ai_engine.preprocessing.image_processor import load_image
from ai_engine.preprocessing.preprocessing_service import prepare_document


def score_funsd_test_subset(
    root: Path | None = None,
    filenames: tuple[str, ...] | None = None,
    preprocess: bool = True,
) -> dict:
    """Score named testing_data images.

    preprocess=True uses the current pipeline preparation, which resizes and does not
    apply median blur, CLAHE, or deskew. preprocess=False reads the original pixels.
    The historical FUNSD test-50 score stays on original pixels and is not recomputed here.
    """
    dataset_root = root or default_funsd_root()
    if dataset_root is None:
        raise FileNotFoundError("FUNSD was not found, so the subset score was not computed.")
    selected = filenames or FUNSD_TEST_OCR_SUBSET
    engine = EasyOCREngine()
    rows = []
    try:
        for filename in selected:
            document = load_document(dataset_root, "testing_data", filename)
            image_rgb, width, height = _image_for_ocr(document["image_path"], preprocess)
            try:
                page = engine.extract_page(image_rgb, 1)
                hypothesis = page.text
            finally:
                del image_rgb
                gc.collect()
            reference = document["reading_order_text"]
            rows.append(
                {
                    "split": "testing_data",
                    "filename": filename,
                    "preprocess": preprocess,
                    "image_width": width,
                    "image_height": height,
                    "reference_words": len(reference.split()),
                    "hypothesis_words": len(hypothesis.split()),
                    "cer": cer(reference, hypothesis),
                    "wer": wer(reference, hypothesis),
                    "reference_text": reference,
                    "hypothesis_text": hypothesis,
                }
            )
    finally:
        engine.close()
        gc.collect()
    cers = [row["cer"] for row in rows if isinstance(row["cer"], float)]
    wers = [row["wer"] for row in rows if isinstance(row["wer"], float)]
    return {
        "computed": True,
        "preprocess": preprocess,
        "scope": "named official testing_data subset",
        "full_dataset_computed": False,
        "full_dataset_reason": "Full-dataset OCR and LLM scores were not computed.",
        "subset": list(selected),
        "files": rows,
        "subset_cer_mean": (sum(cers) / len(cers)) if cers else None,
        "subset_wer_mean": (sum(wers) / len(wers)) if wers else None,
    }


def _image_for_ocr(path: str, preprocess: bool) -> tuple[np.ndarray, int, int]:
    if preprocess:
        prepared = prepare_document(path)
        page = prepared.pages[0]
        return page.image_rgb, page.width, page.height
    image = load_image(path)
    rgb = np.asarray(image, dtype=np.uint8).copy()
    height, width = rgb.shape[:2]
    return rgb, width, height
