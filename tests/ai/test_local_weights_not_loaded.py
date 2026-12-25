"""Local LayoutLM and Donut adapters stay unloaded.

This test does not call from_pretrained and does not import torch or transformers.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

LAYOUTLM_WEIGHT = Path(
    r"F:\Intelligent-Document-Processing\models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin"
)
EXPECTED_WEIGHT_BYTES = 453093832
WORKING_ROOTS = (
    Path(r"C:\Users\info\Intelligent-Document-Processing"),
    Path(r"F:\Intelligent-Document-Processing"),
)


def _assert_adapter_on_working_copy(module_file: str) -> None:
    module_path = Path(module_file).resolve()
    assert any(module_path.is_relative_to(root) for root in WORKING_ROOTS), module_path


def test_layoutlm_adapter_points_at_f_weights_without_loading() -> None:
    before = set(sys.modules)
    from ai_engine.document_ai import layoutlm_engine as layoutlm_module
    from ai_engine.document_ai.layoutlm_engine import (
        LAYOUTLM_HF_DIR,
        LAYOUTLM_IDP_DIR,
        inspect_layoutlm,
    )

    _assert_adapter_on_working_copy(layoutlm_module.__file__)
    added = set(sys.modules) - before
    assert "torch" not in added
    assert "transformers" not in added
    assert LAYOUTLM_HF_DIR == LAYOUTLM_WEIGHT.parent
    assert str(LAYOUTLM_HF_DIR).startswith(r"F:\Intelligent-Document-Processing\models")
    preferred = LAYOUTLM_IDP_DIR if (LAYOUTLM_IDP_DIR / "config.json").is_file() else LAYOUTLM_HF_DIR
    weight = preferred / "pytorch_model.bin"
    if not weight.is_file():
        weight = LAYOUTLM_WEIGHT
    assert weight.is_file()
    report = inspect_layoutlm()
    assert report["executed"] is False
    assert report["model_id"] == "microsoft/layoutlm-base-uncased"
    assert report["weights_dir"] == str(preferred)
    assert str(report["weights_dir"]).startswith("F:\\")
    assert "sequence_length" not in report
    assert "logits" not in report
    added_after_inspect = set(sys.modules) - before
    assert "torch" not in added_after_inspect
    assert "transformers" not in added_after_inspect


def test_layoutlm_checkpoint_has_no_classification_head() -> None:
    import sys as _sys

    before = set(_sys.modules)
    from ai_engine.document_ai.layoutlm_engine import classification_head_report

    report = classification_head_report(LAYOUTLM_WEIGHT.parent)
    assert report["inference_rerun"] is False
    assert report["model_loaded"] is False
    assert report["classification_head"] == "absent"
    assert report["classifier_weight_in_checkpoint"] is False
    assert report["classifier_bias_in_checkpoint"] is False
    assert report["qa_outputs_weight_in_checkpoint"] is False
    assert report["encoder_word_embeddings_present"] is True
    assert report["hidden_size"] == 768
    assert report["num_labels_in_config"] is None
    assert report["id2label_in_config"] is None
    assert report["official_categories_in_checkpoint"] is False
    assert report["weight_bytes"] == EXPECTED_WEIGHT_BYTES
    assert "LayoutLMForSequenceClassification" in report["compatible_untrained_heads"]
    assert "LABEL_0" in report["note"]
    added = set(_sys.modules) - before
    assert "torch" not in added
    assert "transformers" not in added


def test_layoutlm_run_stays_closed_when_the_ram_gate_refuses(monkeypatch) -> None:
    from ai_engine.document_ai.layoutlm_engine import run_layoutlm

    monkeypatch.setattr(
        "ai_engine.document_ai.layoutlm_engine.model_load_block",
        lambda name, minimum: (
            "Free physical RAM is below 3500 MB, so LayoutLM was not loaded."
        ),
    )
    before = set(sys.modules)
    result = run_layoutlm(str(LAYOUTLM_WEIGHT.parent), ["INVOICE", "ACME"])
    assert result["status"] == "unavailable"
    assert result["executed"] is False
    assert "3500" in result["reason"]
    assert "sequence_length" not in result
    added = set(sys.modules) - before
    assert "torch" not in added
    assert "transformers" not in added


def test_donut_adapter_does_not_load_or_invent_text(monkeypatch) -> None:
    before = set(sys.modules)
    from ai_engine.document_ai import donut_engine as donut_module
    from ai_engine.document_ai.donut_engine import DONUT_DIR, DONUT_HF_DIR, DONUT_IDP_DIR, inspect_donut, run_donut

    _assert_adapter_on_working_copy(donut_module.__file__)
    assert DONUT_HF_DIR == Path(r"F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base")
    added = set(sys.modules) - before
    assert "torch" not in added
    assert "transformers" not in added
    assert DONUT_DIR == Path(r"F:\Intelligent-Document-Processing\models\donut")
    report = inspect_donut()
    assert report["executed"] is False
    assert report["model_id"] == "naver-clova-ix/donut-base"
    preferred = DONUT_IDP_DIR if (DONUT_IDP_DIR / "pytorch_model.bin").is_file() else DONUT_HF_DIR
    donut_weight = preferred / "pytorch_model.bin"
    if donut_weight.is_file():
        assert report["weights_dir"] == str(preferred)
        assert "weights are absent" not in report["reason"].lower()
        assert donut_weight.stat().st_size == 809168699
    else:
        assert report["status"] == "unavailable"
        assert report["weights_dir"] is None
        assert "weights are absent" in report["reason"].lower()
    blob = str(report)
    assert "INVOICE" not in blob
    assert "12000" not in blob
    monkeypatch.setattr(
        "ai_engine.document_ai.donut_engine.model_load_block",
        lambda name, minimum: (
            "Free physical RAM is below 5500 MB, so Donut was not loaded."
        ),
    )
    before_run = set(sys.modules)
    result = run_donut(str(DONUT_DIR))
    assert result["executed"] is False
    assert result["status"] == "unavailable"
    assert "5500" in result["reason"]
    added_run = set(sys.modules) - before_run
    assert "torch" not in added_run
    assert "transformers" not in added_run
    assert "sentencepiece" not in added_run
