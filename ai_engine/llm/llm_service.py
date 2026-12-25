"""Ask the local model for one JSON object and retry once if parsing fails."""

from __future__ import annotations

import logging

from ai_engine.llm.json_parser import parse_json_object
from ai_engine.llm.ollama_client import OllamaClient, OllamaError

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self, client: OllamaClient | None = None) -> None:
        self.client = client or OllamaClient()

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        num_predict: int = 400,
    ) -> tuple[dict | None, str | None, list[str]]:
        errors: list[str] = []
        try:
            raw = self.client.chat(system_prompt, user_prompt, num_predict=num_predict)
        except OllamaError as exc:
            logger.error("Local LLM call failed: %s", exc)
            return None, None, [str(exc)]
        parsed, parse_error = parse_json_object(raw)
        if parsed is not None:
            return parsed, raw, errors
        errors.append(parse_error or "Invalid JSON from the local model.")
        retry_system = system_prompt + "\nThe previous answer was not a JSON object. Reply with the JSON object only."
        try:
            raw_retry = self.client.chat(retry_system, user_prompt, num_predict=num_predict)
        except OllamaError as exc:
            errors.append(str(exc))
            return None, raw, errors
        parsed, parse_error = parse_json_object(raw_retry)
        if parsed is None:
            errors.append(parse_error or "Invalid JSON after one retry.")
        return parsed, raw_retry, errors
