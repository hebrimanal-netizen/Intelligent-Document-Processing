"""Score all 50 official FUNSD test images on original pixels.

Does not rewrite funsd_test_subset_scores.json or funsd_test_slice15_original_pixels.json.
Does not score training images. Uses the same preprocess=False path as the 15-image rescore.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.evaluation.funsd_ocr import score_funsd_test_subset

TEST_IMAGES = ROOT / "datasets" / "forms" / "funsd" / "testing_data" / "images"
NAMES = tuple(sorted(path.name for path in TEST_IMAGES.glob("*.png")))


def main() -> None:
    if len(NAMES) != 50:
        raise SystemExit(f"Expected 50 official test images, found {len(NAMES)}.")
    report = score_funsd_test_subset(filenames=NAMES, preprocess=False)
    report["scope"] = "all official testing_data images, original pixels"
    destination = ROOT / "tests" / "ai" / "funsd_test50_original_pixels.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    ranked = sorted(report["files"], key=lambda row: row["cer"] if isinstance(row["cer"], float) else -1, reverse=True)
    print(json.dumps({
        "count": len(report["files"]),
        "preprocess": report["preprocess"],
        "full_dataset_computed": report["full_dataset_computed"],
        "subset_cer_mean": report["subset_cer_mean"],
        "subset_wer_mean": report["subset_wer_mean"],
        "hardest": [
            {"filename": row["filename"], "cer": row["cer"], "wer": row["wer"]}
            for row in ranked[:8]
        ],
    }))


if __name__ == "__main__":
    main()
