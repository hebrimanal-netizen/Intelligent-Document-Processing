"""Real EasyOCR CER/WER on five named FUNSD test images. Nothing is mocked.

The score is only for FUNSD_TEST_OCR_SUBSET. It is not a full-dataset score.
Skipped when the FUNSD copy is absent. Fails when those files exist and a score
cannot be computed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.datasets.funsd import FUNSD_TEST_OCR_SUBSET, default_funsd_root
from ai_engine.evaluation.funsd_ocr import score_funsd_test_subset


def test_funsd_official_test_subset_cer_wer() -> None:
    root = default_funsd_root()
    if root is None:
        pytest.skip("FUNSD copy is not on disk")
    report = score_funsd_test_subset(root)
    destination = ROOT / "tests" / "ai" / "funsd_test_subset_scores.json"
    if not destination.exists():
        destination.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    assert report["computed"] is True
    assert report["full_dataset_computed"] is False
    assert report["subset"] == list(FUNSD_TEST_OCR_SUBSET)
    assert len(report["files"]) == 5
    for row in report["files"]:
        assert row["split"] == "testing_data"
        assert row["reference_words"] > 0
        if row["cer"] is None or row["wer"] is None:
            pytest.fail(f"Score was not computed for {row['filename']}")
        assert isinstance(row["cer"], float)
        assert isinstance(row["wer"], float)
    assert isinstance(report["subset_cer_mean"], float)
    assert isinstance(report["subset_wer_mean"], float)
