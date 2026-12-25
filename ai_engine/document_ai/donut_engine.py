"""Donut availability. Weights are never downloaded.

A forward pass is not field extraction and is not a document class.
Nothing is loaded when this module is imported. run_donut is the explicit
entry point. The default process_document path stays EasyOCR plus Qwen.
"""

from __future__ import annotations

import gc
import json
import os
import subprocess
import sys
from pathlib import Path

from ai_engine.document_ai.common import inspect_local_model, pin_huggingface_cache_to_f
from ai_engine.system_probe import DONUT_MIN_FREE_BYTES, model_load_block

DL_PYTHON = Path(r"F:\idp-envs\dl\Scripts\python.exe")
DONUT_CLI = Path(__file__).resolve().parent / "donut_generate_cli.py"


def _donut_temp_dir() -> Path:
    configured = os.getenv("IDP_TEMP_DIR", "").strip()
    candidates = [Path(configured)] if configured else []
    candidates.extend(
        [
            Path(r"F:\IDP_Models\Donut\outputs"),
            Path(r"D:\IDP-Backup\tmp"),
            Path(r"D:\IDP-tmp"),
        ]
    )
    # generate_donut_cli refuses any path outside F:. Prefer the F: outputs directory.
    candidates = [Path(r"F:\IDP_Models\Donut\outputs"), *candidates]
    for candidate in candidates:
        if not str(candidate):
            continue
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            return candidate
        except OSError:
            continue
    fallback = Path(os.getenv("TEMP") or os.getenv("TMP") or r"D:\IDP-Backup\tmp")
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


DONUT_TEMP_DIR = _donut_temp_dir()

DONUT_DIR = Path(r"F:\Intelligent-Document-Processing\models\donut")
DONUT_HF_DIR = Path(r"F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base")
DONUT_IDP_DIR = Path(r"F:\IDP_Models\Donut\models\naver-clova-ix-donut-base")
DONUT_COMMAND = (
    "pip install transformers sentencepiece\n"
    "huggingface-cli download naver-clova-ix/donut-base "
    "--local-dir F:\\Intelligent-Document-Processing\\models\\huggingface\\naver-clova-ix-donut-base"
)
# HEAD https://huggingface.co/naver-clova-ix/donut-base/resolve/main/pytorch_model.bin
# on 2026-12-07 returned Content-Length 809168699. The file was not downloaded.
DONUT_WEIGHT_REASON = (
    "weights are not in F:\\Intelligent-Document-Processing\\models\\donut or "
    "F:\\Intelligent-Document-Processing\\models\\huggingface\\naver-clova-ix-donut-base. "
    "download is not authorized: a HEAD request on 2026-12-07 reported Content-Length 809168699 "
    "for naver-clova-ix/donut-base pytorch_model.bin, which is above 50 MB, so the file was not downloaded"
)


def _inspect_dir(local_dir: Path) -> dict:
    report = inspect_local_model(
        local_dir=local_dir,
        hub_fragment="donut",
        missing_weight_reason=DONUT_WEIGHT_REASON,
        command=DONUT_COMMAND,
    )
    report["model_id"] = "naver-clova-ix/donut-base"
    return report


def inspect_donut() -> dict:
    """Find local weights without importing transformers or torch.

    The planned F: directory is checked first. A cache under the user profile is not used.
    """
    for candidate in (DONUT_IDP_DIR, DONUT_HF_DIR, DONUT_DIR):
        if (candidate / "config.json").is_file():
            report = _inspect_dir(candidate)
            if report.get("weights_dir"):
                return report
    return _inspect_dir(DONUT_IDP_DIR if (DONUT_IDP_DIR / "config.json").is_file() else DONUT_HF_DIR)


def run_donut(model_dir: str) -> dict:
    """Load Donut with local files only. This function is not called when inspect reports unavailable."""
    blocked = model_load_block("Donut", DONUT_MIN_FREE_BYTES)
    if blocked:
        return {"status": "unavailable", "executed": False, "text": "", "reason": blocked}
    model_path = Path(model_dir)
    if model_path.drive.upper() != "F:":
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": (
                f"Donut path {model_dir!r} is not on F:. "
                "No weights were loaded and no text was invented."
            ),
        }
    pin_huggingface_cache_to_f()
    try:
        from transformers import VisionEncoderDecoderModel
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"transformers could not be imported: {exc}",
        }
    try:
        model = VisionEncoderDecoderModel.from_pretrained(model_dir, local_files_only=True)
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"Donut local load failed and no weights were downloaded: {exc}",
        }
    del model
    gc.collect()
    return {
        "status": "completed",
        "executed": True,
        "text": "",
        "note": "Model load only. This is not field extraction and not a document class.",
    }


def generate_donut_page(model_dir: str, image_rgb) -> dict:
    """Generate Donut text for one page image. EasyOCR text is not replaced.

    The project interpreter does not import transformers. When that package is
    absent, the dl interpreter on F: is used. A RAM refusal invents no text.
    """
    blocked = model_load_block("Donut", DONUT_MIN_FREE_BYTES)
    if blocked:
        return {"status": "unavailable", "executed": False, "text": "", "reason": blocked}
    model_path = Path(model_dir)
    if model_path.drive.upper() != "F:":
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"Donut path {model_dir!r} is not on F:. No text was invented.",
        }
    if image_rgb is None:
        return {
            "status": "not_run",
            "executed": False,
            "text": "",
            "reason": "Donut received no page image. No text was invented.",
        }
    pin_huggingface_cache_to_f()
    DONUT_TEMP_DIR.mkdir(parents=True, exist_ok=True)
    image_path = DONUT_TEMP_DIR / "donut_pipeline_page.png"
    out_path = DONUT_TEMP_DIR / "donut_pipeline_page.json"
    try:
        from PIL import Image
        import numpy as np

        Image.fromarray(np.asarray(image_rgb)).convert("RGB").save(image_path)
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"Donut page image could not be written on F: {exc}",
        }
    python = Path(sys.executable)
    try:
        import transformers  # noqa: F401
    except Exception:
        if not DL_PYTHON.is_file():
            return {
                "status": "unavailable",
                "executed": False,
                "text": "",
                "reason": (
                    "transformers is not installed in this interpreter and "
                    f"{DL_PYTHON} is absent. Donut was not started."
                ),
            }
        python = DL_PYTHON
    command = [str(python), str(DONUT_CLI), str(model_path), str(image_path), str(out_path)]
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=300,
            cwd=str(Path(__file__).resolve().parents[2]),
        )
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"Donut generate process failed: {exc}",
        }
    if not out_path.is_file():
        detail = (completed.stderr or completed.stdout or "no output").strip()
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"Donut generate wrote no JSON. {detail[:400]}",
        }
    payload = json.loads(out_path.read_text(encoding="utf-8"))
    text = str(payload.get("text") or "")
    executed = bool(payload.get("executed")) and bool(text.strip())
    return {
        "status": "completed" if executed else "unavailable",
        "executed": executed,
        "text": text if executed else "",
        "reason": payload.get("reason"),
        "python": str(python),
        "note": "Donut decoder output. EasyOCR remains the pipeline text. No field was extracted.",
    }
