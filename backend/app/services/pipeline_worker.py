"""Child-process entry point for the AI pipeline.

A native OCR/torch crash must stay inside this process. FastAPI only reads
the JSON file written here, or records a handled failure.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from pathlib import Path


def _prepare_environment() -> None:
    backend_dir = Path(__file__).resolve().parents[2]
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    from app.config import settings

    root = str(settings.ai_project_root)
    if root not in sys.path:
        sys.path.insert(0, root)
    os.environ.setdefault(
        "EASYOCR_MODEL_DIR",
        str(settings.ai_project_root / "models" / "easyocr")
        if (settings.ai_project_root / "models" / "easyocr").is_dir()
        else r"F:\Intelligent-Document-Processing\models\easyocr",
    )
    os.environ.setdefault("HF_HOME", r"F:\Intelligent-Document-Processing\models\huggingface")
    os.environ.setdefault("OLLAMA_MODELS", r"F:\Intelligent-Document-Processing\models\ollama")
    os.environ.setdefault("OLLAMA_HOST", settings.ollama_host)
    os.environ.setdefault("OLLAMA_MODEL", settings.ollama_model)
    os.environ.setdefault("BUSINESS_CLASSIFIER_PATH", str(settings.business_classifier_path))
    os.environ.setdefault(
        "BUSINESS_CLASSIFIER_INTEGRATION", str(settings.business_classifier_integration)
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the IDP pipeline in a child process.")
    parser.add_argument("--file", required=True)
    parser.add_argument("--document-type", default=None)
    parser.add_argument("--ocr-engine", default=None)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        _prepare_environment()
        from ai_engine.classification.business_classifier import load_business_classifier
        from ai_engine.pipeline import process_document

        load_business_classifier()

        result = process_document(
            args.file,
            document_type=args.document_type or None,
            ocr_engine=args.ocr_engine or None,
        )
        if not isinstance(result, dict):
            raise RuntimeError("Le pipeline IA n'a pas renvoyé un objet JSON.")
        out_path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        return 0
    except Exception as exc:
        payload = {
            "ok": False,
            "error": str(exc),
            "traceback": traceback.format_exc(),
        }
        try:
            out_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
