"""Runtime settings for the AI module.

The default local model is the Qwen tag already installed in Ollama.
OLLAMA_MODEL may name another local Qwen, Llama, or Mistral tag.
No cloud model is requested.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


INSTALLED_OLLAMA_MODEL = "qwen2.5:1.5b"
# Accepted names only. Qwen stays the pipeline default. Neither tag is pulled here.
OPTIONAL_EXPLICIT_OLLAMA_TAGS = ("llama3.2:1b", "mistral:7b")
_LOCAL_MODEL_PREFIXES = ("qwen", "llama", "mistral")


def resolve_ollama_model(raw: str | None) -> tuple[str, str | None]:
    """Return a local Qwen, Llama, or Mistral tag. Omitted values stay on Qwen.

    This does not contact Ollama and does not download a model. An unknown
    family keeps the default and returns a warning.
    """
    if raw is None or str(raw).strip() == "":
        return INSTALLED_OLLAMA_MODEL, None
    name = str(raw).strip()
    family = name.split(":", 1)[0].lower()
    if family.startswith(_LOCAL_MODEL_PREFIXES):
        return name, None
    return INSTALLED_OLLAMA_MODEL, (
        f"OLLAMA_MODEL {name!r} is not a Qwen, Llama, or Mistral tag. "
        f"The default {INSTALLED_OLLAMA_MODEL} is used. No model was downloaded."
    )


def normalize_ollama_host(raw: str | None) -> str:
    host = (raw or "http://127.0.0.1:11434").strip().rstrip("/")
    if host and "://" not in host:
        host = "http://" + host
    return host


_OLLAMA_MODEL, _OLLAMA_MODEL_WARNING = resolve_ollama_model(os.getenv("OLLAMA_MODEL"))


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def resolve_max_pages(raw: str | None, default: int = 11) -> tuple[int, str | None]:
    """Return a positive page cap. Omitted values keep the default.

    A non-integer, zero, or negative value is not used as an unlimited cap.
    The default is kept and the reason is returned for the caller to record.
    """
    if raw is None or str(raw).strip() == "":
        return default, None
    text = str(raw).strip()
    try:
        value = int(text)
    except ValueError:
        return default, f"AI_MAX_PAGES value {raw!r} is not an integer. The default {default} is used."
    if value <= 0:
        return default, (
            f"AI_MAX_PAGES value {value} is not a positive page limit. The default {default} is used."
        )
    return value, None


_PAGE_LIMIT, _PAGE_LIMIT_WARNING = resolve_max_pages(os.getenv("AI_MAX_PAGES"), 11)


def resolve_ocr_languages(raw: str | None) -> tuple[tuple[str, ...], str | None]:
    """Map AI_OCR_LANG to EasyOCR languages. Omitted or unknown values stay English.

    fr selects the Latin recognition model already used by EasyOCR for French.
    It does not remove the English weights.
    """
    if raw is None or str(raw).strip() == "" or str(raw).strip().lower() == "en":
        return ("en",), None
    if str(raw).strip().lower() == "fr":
        return ("fr",), None
    return ("en",), f"AI_OCR_LANG value {raw!r} is not en or fr. English is used."


_OCR_LANGUAGES, _OCR_LANGUAGE_WARNING = resolve_ocr_languages(os.getenv("AI_OCR_LANG"))


@dataclass(frozen=True)
class Settings:
    ocr_engine: str = os.getenv("AI_OCR_ENGINE", "easyocr").strip().lower()
    ollama_host: str = normalize_ollama_host(os.getenv("OLLAMA_HOST"))
    ollama_model: str = _OLLAMA_MODEL
    ollama_model_warning: str | None = _OLLAMA_MODEL_WARNING
    ollama_timeout_seconds: float = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"))
    easyocr_model_dir: Path = Path(
        os.getenv("EASYOCR_MODEL_DIR", r"F:\Intelligent-Document-Processing\models\easyocr")
    )
    easyocr_languages: tuple[str, ...] = _OCR_LANGUAGES
    ocr_language_warning: str | None = _OCR_LANGUAGE_WARNING
    llm_max_chunks: int = _int_env("AI_LLM_MAX_CHUNKS", 12)
    max_file_mb: int = _int_env("AI_MAX_FILE_MB", 20)
    max_pages: int = _PAGE_LIMIT
    max_pages_warning: str | None = _PAGE_LIMIT_WARNING
    max_image_side: int = _int_env("AI_MAX_IMAGE_SIDE", 1800)
    pdf_dpi: int = _int_env("AI_PDF_DPI", 160)
    llm_max_chars: int = _int_env("AI_LLM_MAX_CHARS", 4000)
    allowed_suffixes: tuple[str, ...] = (".pdf", ".jpg", ".jpeg", ".png")
    business_classifier_path: str = os.getenv(
        "BUSINESS_CLASSIFIER_PATH",
        r"D:\IDP-Backup\training\business_classifier_final_2026-12-23\business_tfidf_logreg.joblib",
    )


settings = Settings()
