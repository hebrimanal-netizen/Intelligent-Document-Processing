"""Call the existing AI pipeline. Results are never invented or mocked.

The pipeline runs in a child process. EasyOCR/torch have already aborted the
Windows interpreter with 0xC0000005; isolating that native crash keeps FastAPI
alive and lets the document be marked failed.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import threading
import uuid
from pathlib import Path
from typing import Any

from app.config import BACKEND_DIR, settings

logger = logging.getLogger(__name__)

_PIPELINE_LOCK = threading.Lock()
_IMPORT_ERROR: str | None = None
_NATIVE_CRASH_CODES = {3221225477, -1073741819}  # 0xC0000005


def _prepare_environment() -> None:
    root = str(settings.ai_project_root)
    if root not in sys.path:
        sys.path.insert(0, root)
    easyocr_dir = settings.ai_project_root / "models" / "easyocr"
    if not easyocr_dir.is_dir():
        easyocr_dir = Path(r"F:\Intelligent-Document-Processing\models\easyocr")
    os.environ.setdefault("EASYOCR_MODEL_DIR", str(easyocr_dir))
    os.environ.setdefault("HF_HOME", r"F:\Intelligent-Document-Processing\models\huggingface")
    os.environ.setdefault("OLLAMA_MODELS", r"F:\Intelligent-Document-Processing\models\ollama")
    os.environ.setdefault("OLLAMA_HOST", settings.ollama_host)
    os.environ.setdefault("OLLAMA_MODEL", settings.ollama_model)
    os.environ.setdefault("BUSINESS_CLASSIFIER_PATH", str(settings.business_classifier_path))
    os.environ.setdefault(
        "BUSINESS_CLASSIFIER_INTEGRATION", str(settings.business_classifier_integration)
    )


def pipeline_available() -> tuple[bool, str]:
    global _IMPORT_ERROR
    try:
        _prepare_environment()
        from ai_engine.pipeline import process_document  # noqa: F401

        return True, "ai_engine.pipeline.process_document"
    except Exception as exc:
        _IMPORT_ERROR = str(exc)
        return False, _IMPORT_ERROR


def free_ram_mb() -> int | None:
    try:
        import ctypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        status = MEMORYSTATUSEX()
        status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return None
        return int(status.ullAvailPhys // (1024 * 1024))
    except Exception:
        return None


def _child_env() -> dict[str, str]:
    env = os.environ.copy()
    temp_dir = str(settings.idp_temp_dir)
    env["TEMP"] = temp_dir
    env["TMP"] = temp_dir
    env["IDP_TEMP_DIR"] = temp_dir
    pythonpath = [str(BACKEND_DIR), str(settings.ai_project_root)]
    existing = env.get("PYTHONPATH", "")
    if existing:
        pythonpath.append(existing)
    env["PYTHONPATH"] = os.pathsep.join(pythonpath)
    env.setdefault("EASYOCR_MODEL_DIR", os.environ.get("EASYOCR_MODEL_DIR", r"F:\Intelligent-Document-Processing\models\easyocr"))
    env.setdefault("HF_HOME", r"F:\Intelligent-Document-Processing\models\huggingface")
    env.setdefault("OLLAMA_HOST", settings.ollama_host)
    env.setdefault("OLLAMA_MODEL", settings.ollama_model)
    env.setdefault("BUSINESS_CLASSIFIER_PATH", str(settings.business_classifier_path))
    env.setdefault("BUSINESS_CLASSIFIER_INTEGRATION", str(settings.business_classifier_integration))
    env.setdefault("OMP_NUM_THREADS", "2")
    return env


def run_pipeline(
    file_path: str,
    document_type: str | None = None,
    ocr_engine: str | None = None,
) -> dict[str, Any]:
    """Run the real process_document function with the pipeline defaults.

    ocr_engine is omitted so EasyOCR stays selected. document_type is omitted
    unless the caller asked for a schema. The default local model remains
    qwen2.5:1.5b through Ollama.
    """
    _prepare_environment()
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    free_mb = free_ram_mb()
    minimum = settings.pipeline_min_free_mb
    if free_mb is not None and free_mb < minimum:
        raise RuntimeError(
            f"RAM physique libre insuffisante ({free_mb} Mo, minimum {minimum} Mo). "
            "Le pipeline OCR/Qwen n'a pas été démarré et le serveur reste disponible."
        )

    settings.idp_temp_dir.mkdir(parents=True, exist_ok=True)
    out_path = settings.idp_temp_dir / f"pipeline_{uuid.uuid4().hex}.json"
    command = [
        sys.executable,
        "-m",
        "app.services.pipeline_worker",
        "--file",
        str(path),
        "--out",
        str(out_path),
    ]
    if document_type:
        command.extend(["--document-type", document_type])
    if ocr_engine:
        command.extend(["--ocr-engine", ocr_engine])

    logger.info(
        "pipeline_start",
        extra={"file_path": str(path), "document_type": document_type, "isolated": True, "free_ram_mb": free_mb},
    )
    with _PIPELINE_LOCK:
        try:
            completed = subprocess.run(
                command,
                cwd=str(BACKEND_DIR),
                env=_child_env(),
                capture_output=True,
                text=True,
                timeout=settings.pipeline_timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                f"Le pipeline IA a dépassé {settings.pipeline_timeout_seconds} secondes. "
                "Le processus enfant a été arrêté, le serveur FastAPI reste disponible."
            ) from exc

        payload: dict[str, Any] | None = None
        if out_path.is_file():
            try:
                loaded = json.loads(out_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    payload = loaded
            except (OSError, json.JSONDecodeError):
                payload = None
            finally:
                out_path.unlink(missing_ok=True)

    if completed.returncode != 0:
        detail = ""
        if payload and payload.get("error"):
            detail = str(payload["error"])
        elif completed.stderr:
            detail = completed.stderr.strip()[-800:]
        if completed.returncode in _NATIVE_CRASH_CODES or completed.returncode == 3221225477:
            raise RuntimeError(
                "Le processus OCR/Qwen s'est arrêté brutalement "
                f"(code {completed.returncode}). Le serveur FastAPI n'a pas été arrêté. {detail}".strip()
            )
        raise RuntimeError(
            f"Le pipeline IA a échoué dans le processus isolé (code {completed.returncode}). {detail}".strip()
        )

    if payload is None:
        raise RuntimeError("Le pipeline IA isolé n'a pas renvoyé de JSON exploitable.")
    if payload.get("ok") is False and "document_type" not in payload:
        raise RuntimeError(str(payload.get("error") or "Échec du pipeline IA isolé."))

    logger.info(
        "pipeline_done",
        extra={
            "file_path": str(path),
            "document_type": payload.get("document_type"),
            "processing_status": payload.get("processing_status"),
            "isolated": True,
        },
    )
    return payload
