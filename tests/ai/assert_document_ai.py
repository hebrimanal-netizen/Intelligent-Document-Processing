"""LayoutLM may complete a forward pass. It must not invent a class or fields."""

from __future__ import annotations


def assert_document_ai_honest(analysis: dict) -> None:
    layout = analysis["layoutlm"]
    donut = analysis["donut"]
    assert donut["executed"] is False
    status = analysis["status"]
    if status == "completed":
        assert analysis["model"] == "layoutlm"
        assert layout["executed"] is True
        assert layout.get("sequence_length")
        assert layout.get("hidden_size") == 768
        assert layout.get("classification_head_created") is False
        assert layout.get("predicted_class") is None
        assert layout.get("logits") is None
        assert "not field extraction" in str(analysis.get("detail") or "").lower()
        return
    assert status == "not_run"
    assert layout["executed"] is False
