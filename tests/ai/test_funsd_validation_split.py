"""The validation list comes only from training. It skips if FUNSD is absent."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

LIST_PATH = ROOT / "datasets" / "forms" / "funsd" / "validation_from_training.json"


def test_validation_files_are_training_documents_and_not_test_documents() -> None:
    training = ROOT / "datasets" / "forms" / "funsd" / "training_data" / "images"
    testing = ROOT / "datasets" / "forms" / "funsd" / "testing_data" / "images"
    if not training.is_dir() or not testing.is_dir() or not LIST_PATH.is_file():
        pytest.skip("FUNSD copy or validation list is not on disk")
    payload = json.loads(LIST_PATH.read_text(encoding="utf-8"))
    names = payload["filenames"]
    assert payload["validation_count"] == 20
    assert len(names) == 20
    assert len(set(names)) == 20
    train_names = {path.name for path in training.glob("*.png")}
    test_names = {path.name for path in testing.glob("*.png")}
    assert len(train_names) == 149
    assert len(test_names) == 50
    assert set(names) <= train_names
    assert set(names).isdisjoint(test_names)
