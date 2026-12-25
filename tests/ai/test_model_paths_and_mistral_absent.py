"""Local model paths and Mistral absence. No download and no model load."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import settings
from ai_engine.ocr.paddle_ocr_engine import PADDLE_WEIGHTS
from ai_engine.ocr.tesseract_engine import find_tesseract_binary


def test_easyocr_default_weights_stay_on_f() -> None:
    assert settings.ocr_engine == "easyocr"
    assert str(settings.easyocr_model_dir).startswith(r"F:\Intelligent-Document-Processing\models\easyocr")
    assert (settings.easyocr_model_dir / "craft_mlt_25k.pth").is_file()
    assert (settings.easyocr_model_dir / "english_g2.pth").is_file()


def test_paddle_and_tesseract_paths_stay_on_f() -> None:
    for path in PADDLE_WEIGHTS.values():
        assert str(path).startswith(r"F:\Intelligent-Document-Processing\models\paddleocr")
        assert path.is_dir()
    binary = find_tesseract_binary()
    assert binary is not None
    assert str(binary).upper().startswith("F:")
    assert binary.is_file()


def test_mistral_manifest_is_absent_and_qwen_llama_remain() -> None:
    root = Path(r"F:\Intelligent-Document-Processing\models\ollama\manifests\registry.ollama.ai\library")
    assert (root / "qwen2.5" / "1.5b").is_file()
    assert (root / "llama3.2" / "1b").is_file()
    assert not (root / "mistral" / "7b").exists()
    blob = Path(r"F:\Intelligent-Document-Processing\results\mistral_install_blocked_2026-12-20_1628.json")
    assert blob.is_file()
