"""Local model selection. No download and no cloud host."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.config import (
    INSTALLED_OLLAMA_MODEL,
    OPTIONAL_EXPLICIT_OLLAMA_TAGS,
    resolve_ollama_model,
    settings,
)
from ai_engine.llm.ollama_client import OllamaClient, OllamaError


def test_default_model_remains_qwen() -> None:
    assert INSTALLED_OLLAMA_MODEL == "qwen2.5:1.5b"
    assert resolve_ollama_model(None) == ("qwen2.5:1.5b", None)
    assert resolve_ollama_model("  ")[0] == "qwen2.5:1.5b"
    if not (os.getenv("OLLAMA_MODEL") or "").strip():
        assert settings.ollama_model == "qwen2.5:1.5b"


def test_llama_mistral_and_qwen_tags_are_selectable_names() -> None:
    assert OPTIONAL_EXPLICIT_OLLAMA_TAGS == ("llama3.2:1b", "mistral:7b")
    assert resolve_ollama_model("llama3.2:1b") == ("llama3.2:1b", None)
    assert resolve_ollama_model("llama3.1:8b")[0] == "llama3.1:8b"
    assert resolve_ollama_model("mistral:7b")[0] == "mistral:7b"
    assert resolve_ollama_model("qwen2.5:1.5b")[0] == "qwen2.5:1.5b"
    assert resolve_ollama_model(None)[0] == "qwen2.5:1.5b"
    OllamaClient(model="llama3.2:1b")
    OllamaClient(model="llama3.1:8b")
    OllamaClient(model="mistral:7b")
    OllamaClient(model="qwen2.5:1.5b")


def test_llama32_and_mistral_are_refused_when_the_tag_is_absent() -> None:
    for tag in OPTIONAL_EXPLICIT_OLLAMA_TAGS:
        client = OllamaClient(model=tag)
        client.list_models = lambda: ["qwen2.5:1.5b"]  # type: ignore[method-assign]
        with pytest.raises(OllamaError) as caught:
            client.ensure_model()
        message = str(caught.value)
        assert tag in message
        assert "not installed" in message
        assert "No model was downloaded" in message
        assert "ollama pull" in message


def test_a_missing_model_name_is_refused_without_a_pull() -> None:
    client = OllamaClient(model="llama3.1:8b")
    client.list_models = lambda: ["qwen2.5:1.5b"]  # type: ignore[method-assign]
    with pytest.raises(OllamaError) as caught:
        client.ensure_model()
    message = str(caught.value)
    assert "not installed" in message
    assert "No model was downloaded" in message
    assert "ollama pull" in message


def test_a_non_local_host_is_refused_before_any_request() -> None:
    with pytest.raises(OllamaError) as caught:
        OllamaClient(host="https://example.com", model="qwen2.5:1.5b")
    assert "No request was sent" in str(caught.value)


def test_an_unrelated_model_name_is_refused() -> None:
    with pytest.raises(OllamaError) as caught:
        OllamaClient(model="gpt-4o")
    assert "qwen2.5:1.5b" in str(caught.value)
    assert "No request was sent" in str(caught.value)
