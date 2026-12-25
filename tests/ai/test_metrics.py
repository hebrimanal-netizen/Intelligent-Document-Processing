"""Unit tests for CER, WER, and field F1. No dataset score is invented."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.evaluation.metrics import cer, evaluate_annotation_file, field_scores, wer


def test_cer_and_wer_on_tiny_strings() -> None:
    assert cer("kitten", "kitten") == 0.0
    assert cer("kitten", "sitting") == 0.5
    assert cer("sitting", "kitten") == 3 / 7
    assert cer("", "") == 0.0
    assert cer("", "a") is None
    assert cer("a", "") == 1.0
    assert wer("the cat", "the cat") == 0.0
    assert wer("the dog", "the cat") == 0.5
    assert wer("", "hello") is None


def test_field_f1_counts_exact_matches_only() -> None:
    scores = field_scores(
        {"a": "1", "b": "9", "c": None},
        {"a": "1", "b": "2", "c": None},
        ("a", "b", "c"),
    )
    assert scores["computed"] is True
    assert scores["tp"] == 1
    assert scores["fp"] == 1
    assert scores["fn"] == 1
    assert scores["precision"] == 0.5
    assert scores["recall"] == 0.5
    assert scores["f1"] == 0.5


def test_missing_annotation_file_is_not_scored(tmp_path: Path) -> None:
    report = evaluate_annotation_file(tmp_path / "annotations.json")
    assert report["computed"] is False
    assert report["cer"] is None
    assert report["wer"] is None
    assert report["f1"] is None
    assert "not computed" in report["reason"].lower()
