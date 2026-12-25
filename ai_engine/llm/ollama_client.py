"""HTTP client for the local Ollama server.

Qwen, Llama, and Mistral tags are accepted by name. The pipeline default
remains qwen2.5:1.5b even when llama3.2:1b or mistral:7b is passed explicitly.
A tag that is not already installed is refused. This client does not pull
models, does not write under C:\\Users\\info\\.ollama, and does not call any
host other than the local Ollama URL.
"""

from __future__ import annotations

import logging
from urllib.parse import urlparse

import httpx

from ai_engine.config import INSTALLED_OLLAMA_MODEL, settings

logger = logging.getLogger(__name__)

_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
_ALLOWED_PREFIXES = ("qwen", "llama", "mistral")


class OllamaError(RuntimeError):
    """The local Ollama call did not succeed."""


def _require_local_host(host: str) -> None:
    parsed = urlparse(host)
    hostname = (parsed.hostname or "").lower()
    if parsed.scheme not in {"http", "https"} or hostname not in _LOCAL_HOSTS:
        raise OllamaError(f"Ollama host {host!r} is not the local server. No request was sent.")


def _require_allowed_model(model: str) -> None:
    family = model.split(":", 1)[0].lower()
    if not family.startswith(_ALLOWED_PREFIXES):
        raise OllamaError(
            f"Model {model!r} is not a local Qwen, Llama, or Mistral tag. "
            f"The default is {INSTALLED_OLLAMA_MODEL}. No request was sent and no model was downloaded."
        )


class OllamaClient:
    def __init__(self, host: str | None = None, model: str | None = None, timeout: float | None = None) -> None:
        self.host = (host or settings.ollama_host).rstrip("/")
        self.model = model or settings.ollama_model
        self.timeout = timeout if timeout is not None else settings.ollama_timeout_seconds
        _require_local_host(self.host)
        _require_allowed_model(self.model)

    def list_models(self) -> list[str]:
        try:
            response = httpx.get(f"{self.host}/api/tags", timeout=10)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise OllamaError(f"Ollama is not reachable at {self.host}: {exc}") from exc
        payload = response.json()
        return [str(item.get("name", "")) for item in payload.get("models", [])]

    def ensure_model(self) -> None:
        names = self.list_models()
        if self.model not in names:
            raise OllamaError(
                f"Ollama is running but {self.model} is not installed. "
                "No model was downloaded. Install it only after approval with: "
                f"ollama pull {self.model}"
            )

    def chat(self, system_prompt: str, user_prompt: str, num_predict: int = 400) -> str:
        self.ensure_model()
        body = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "keep_alive": 0,
            "options": {"temperature": 0, "num_ctx": 2048, "num_predict": num_predict},
        }
        try:
            response = httpx.post(f"{self.host}/api/chat", json=body, timeout=self.timeout)
            response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise OllamaError(f"Ollama timed out after {self.timeout} seconds.") from exc
        except httpx.HTTPError as exc:
            raise OllamaError(f"Ollama request failed: {exc}") from exc
        content = response.json().get("message", {}).get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise OllamaError("Ollama returned an empty message.")
        logger.info("Ollama model %s returned %s characters", self.model, len(content))
        return content
