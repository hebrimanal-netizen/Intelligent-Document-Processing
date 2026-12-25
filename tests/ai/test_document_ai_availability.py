"""Document AI availability on this machine. No model is loaded and no text is invented."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import settings
from ai_engine.document_ai.document_ai_service import analyze_document
from ai_engine.document_ai.layoutlm_engine import inspect_layoutlm
from ai_engine.ocr.ocr_service import build_engine

LAYOUTLM_WEIGHT = Path(
    r"F:\Intelligent-Document-Processing\models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin"
)


def test_default_ocr_stays_easyocr_and_does_not_import_document_models() -> None:
    before = set(sys.modules)
    engine = build_engine()
    report = analyze_document()
    assert settings.ocr_engine == "easyocr"
    assert engine.name == "easyocr"
    assert report["status"] == "not_run"
    assert report["model"] is None
    added = set(sys.modules) - before
    assert "transformers" not in added
    assert "torch" not in added
    assert "paddle" not in added
    assert "paddleocr" not in added
    assert "easyocr" not in added


def test_layoutlm_and_donut_are_not_executed() -> None:
    report = analyze_document()
    assert report["status"] == "not_run"
    assert report["model"] is None
    assert report["detail"] == "LayoutLM and Donut were not executed."
    layout = report["layoutlm"]
    donut = report["donut"]
    for component in (layout, donut):
        assert component["status"] == "unavailable"
        assert component["executed"] is False
        assert "transformers is not installed" in component["reason"].lower()
        assert component["command"]
        assert r"Intelligent-Document-Processing\models" in component["command"]
        assert component["ram"]["free_bytes"] > 0
        assert "sequence_length" not in component
        assert "tokens" not in component
    donut_reason = donut["reason"].lower()
    donut_weight = Path(
        r"F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base\pytorch_model.bin"
    )
    donut_idp = Path(r"F:\IDP_Models\Donut\models\naver-clova-ix-donut-base")
    if (donut_idp / "pytorch_model.bin").is_file():
        assert donut["weights_dir"] == str(donut_idp)
        assert "weights are absent" not in donut_reason
        assert donut["executed"] is False
    elif donut_weight.is_file():
        assert donut["weights_dir"] == str(donut_weight.parent)
        assert "weights are absent" not in donut_reason
        assert donut["executed"] is False
    else:
        assert "weights are absent" in donut_reason
        assert "not downloaded" in donut_reason or "download is not authorized" in donut_reason
    layout_idp = Path(r"F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlm-base-uncased")
    if (layout_idp / "pytorch_model.bin").is_file() or (layout_idp / "config.json").is_file():
        assert layout["weights_dir"] == str(layout_idp)
        assert "weights are absent" not in layout["reason"].lower()
    elif LAYOUTLM_WEIGHT.is_file():
        assert layout["weights_dir"] == str(LAYOUTLM_WEIGHT.parent)
        assert "weights are absent" not in layout["reason"].lower()
    else:
        assert layout["weights_dir"] is None
        assert "weights are absent" in layout["reason"].lower()


def test_layoutlm_missing_dirs_report_absent_weights(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("HF_HOME", str(tmp_path / "empty-hf"))
    monkeypatch.setattr(
        "ai_engine.document_ai.layoutlm_engine.LAYOUTLM_DIR",
        tmp_path / "missing-layoutlm",
    )
    monkeypatch.setattr(
        "ai_engine.document_ai.layoutlm_engine.LAYOUTLM_HF_DIR",
        tmp_path / "missing-hf",
    )
    monkeypatch.setattr(
        "ai_engine.document_ai.layoutlm_engine.LAYOUTLM_IDP_DIR",
        tmp_path / "missing-idp",
    )
    report = inspect_layoutlm()
    assert report["status"] == "unavailable"
    assert report["executed"] is False
    assert report["weights_dir"] is None
    reason = report["reason"].lower()
    assert "transformers is not installed" in reason
    assert "weights are absent" in reason
    assert "sequence_length" not in report
    assert "invoice" not in reason
