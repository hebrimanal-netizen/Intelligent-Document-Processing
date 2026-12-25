"""FUNSD loader checks. Skips if the local copy is absent. Does not run OCR."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.datasets.funsd import (
    FUNSD_TEST_OCR_SUBSET,
    default_funsd_root,
    load_document,
    validate_funsd,
)


def test_funsd_splits_and_subset_files() -> None:
    root = default_funsd_root()
    if root is None:
        pytest.skip("FUNSD copy is not on disk")
    report = validate_funsd(root)
    assert report["counts"]["training_data"]["images"] == 149
    assert report["counts"]["testing_data"]["images"] == 50
    assert report["validation_directory_present"] is False
    assert report["shared_stems"] == []
    for filename in FUNSD_TEST_OCR_SUBSET:
        document = load_document(root, "testing_data", filename)
        assert document["split"] == "testing_data"
        assert document["reading_order_text"].strip()
        assert document["words"]
        assert document["entities"]
        relation_count = 0
        for entity in document["entities"]:
            assert entity["label"] in {"question", "answer", "header", "other"}
            assert isinstance(entity["box"], list)
            assert isinstance(entity["linking"], list)
            relation_count += len(entity["linking"])
            for word in entity["words"]:
                assert "text" in word and "box" in word
        assert relation_count > 0
    if report["bad_word_boxes"]:
        pytest.fail(f"FUNSD word boxes failed validation: {report['bad_word_boxes']}")
