"""Score official FUNSD test images on original pixels. Does not rewrite the baseline JSON."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.evaluation.funsd_ocr import score_funsd_test_subset

TEST_IMAGES = ROOT / "datasets" / "forms" / "funsd" / "testing_data" / "images"
SLICE = tuple(sorted(path.name for path in TEST_IMAGES.glob("*.png"))[:15])


def main() -> None:
    report = score_funsd_test_subset(filenames=SLICE, preprocess=False)
    destination = ROOT / "tests" / "ai" / "funsd_test_slice15_original_pixels.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    five = [row for row in report["files"] if row["filename"] in {
        "82092117.png",
        "82200067_0069.png",
        "82250337_0338.png",
        "82251504.png",
        "82252956_2958.png",
    }]
    cers = [row["cer"] for row in five]
    wers = [row["wer"] for row in five]
    print(json.dumps({
        "slice": report["subset"],
        "slice_cer_mean": report["subset_cer_mean"],
        "slice_wer_mean": report["subset_wer_mean"],
        "five_cer_mean": sum(cers) / len(cers),
        "five_wer_mean": sum(wers) / len(wers),
        "files": [
            {"filename": row["filename"], "cer": row["cer"], "wer": row["wer"],
             "hyp_words": row["hypothesis_words"], "ref_words": row["reference_words"]}
            for row in report["files"]
        ],
    }))


if __name__ == "__main__":
    main()
