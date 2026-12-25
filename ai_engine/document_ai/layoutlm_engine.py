"""LayoutLM availability. Weights are never downloaded.

A forward pass is not field extraction and is not a document class.
Nothing is loaded when this module is imported. run_layoutlm is the explicit
entry point. The default process_document path stays EasyOCR plus Qwen.
"""

from __future__ import annotations

import gc
import json
import os
import subprocess
from pathlib import Path

from ai_engine.document_ai.common import inspect_local_model, pin_huggingface_cache_to_f
from ai_engine.system_probe import LAYOUTLM_MIN_FREE_BYTES, model_load_block

DL_PYTHON = Path(r"F:\idp-envs\dl\Scripts\python.exe")
LAYOUTLM_CLI = Path(__file__).resolve().parent / "layoutlm_forward_cli.py"

LAYOUTLM_DIR = Path(r"F:\Intelligent-Document-Processing\models\layoutlm")
# Local copy written on F: by a separate process. This module does not download it.
LAYOUTLM_HF_DIR = Path(r"F:\Intelligent-Document-Processing\models\huggingface\microsoft-layoutlm-base-uncased")
LAYOUTLM_IDP_DIR = Path(r"F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlm-base-uncased")
LAYOUTLMV3_IDP_DIR = Path(r"F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlmv3-base")
LAYOUTLM_COMMAND = (
    "pip install transformers\n"
    "huggingface-cli download microsoft/layoutlm-base-uncased --local-dir F:\\Intelligent-Document-Processing\\models\\layoutlm"
)
# Used only when neither local directory contains config.json.
LAYOUTLM_WEIGHT_REASON = (
    "weights are not in F:\\Intelligent-Document-Processing\\models\\layoutlm or "
    "F:\\Intelligent-Document-Processing\\models\\huggingface\\microsoft-layoutlm-base-uncased, so LayoutLM was not loaded"
)


_HEAD_NEEDLES = (
    b"classifier.weight",
    b"classifier.bias",
    b"qa_outputs.weight",
    b"embeddings.word_embeddings.weight",
    b"pooler.dense.weight",
)
_HEAD_CACHE: dict[tuple[str, int, int], dict] = {}


def _scan_weight_keys(path: Path) -> dict[str, bool]:
    """Look for state-dict names in the pickle. Tensors are not unpickled."""
    found = {needle.decode("ascii"): False for needle in _HEAD_NEEDLES}
    if not path.is_file():
        return found
    tail = b""
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            window = tail + chunk
            for needle in _HEAD_NEEDLES:
                name = needle.decode("ascii")
                if not found[name] and needle in window:
                    found[name] = True
            tail = window[-80:]
    return found


def classification_head_report(model_dir: Path | None = None) -> dict:
    """Say whether this checkpoint already contains a classification head.

    The file is scanned as bytes. Transformers and torch are not imported,
    and from_pretrained is not called.
    """
    directory = LAYOUTLM_HF_DIR if model_dir is None else Path(model_dir)
    weight_path = directory / "pytorch_model.bin"
    config_path = directory / "config.json"
    stamp = (0, 0)
    if weight_path.is_file():
        stat = weight_path.stat()
        stamp = (int(stat.st_size), int(stat.st_mtime))
    cache_key = (str(directory), stamp[0], stamp[1])
    cached = _HEAD_CACHE.get(cache_key)
    if cached is not None:
        return dict(cached)
    config: dict = {}
    if config_path.is_file():
        config = json.loads(config_path.read_text(encoding="utf-8"))
    keys = _scan_weight_keys(weight_path)
    head_present = bool(keys["classifier.weight"] or keys["classifier.bias"] or keys["qa_outputs.weight"])
    report = {
        "inference_rerun": False,
        "model_loaded": False,
        "classification_head": "present" if head_present else "absent",
        "classifier_weight_in_checkpoint": keys["classifier.weight"],
        "classifier_bias_in_checkpoint": keys["classifier.bias"],
        "qa_outputs_weight_in_checkpoint": keys["qa_outputs.weight"],
        "encoder_word_embeddings_present": keys["embeddings.word_embeddings.weight"],
        "pooler_present": keys["pooler.dense.weight"],
        "hidden_size": config.get("hidden_size"),
        "num_labels_in_config": config.get("num_labels"),
        "id2label_in_config": config.get("id2label"),
        "architectures_in_config": config.get("architectures"),
        "weight_bytes": stamp[0],
        "compatible_untrained_heads": [
            "LayoutLMForSequenceClassification",
            "LayoutLMForTokenClassification",
        ],
        "library_default_num_labels_if_a_new_head_is_built": 2,
        "official_categories_in_checkpoint": False,
        "note": (
            "microsoft/layoutlm-base-uncased is an encoder. A new linear head can sit on "
            "hidden_size 768, but that head is not in pytorch_model.bin and was not created. "
            "The library default for a newly built head is 2 labels named LABEL_0 and LABEL_1. "
            "Those names are not the four official document categories. No class was predicted."
        ),
    }
    _HEAD_CACHE[cache_key] = report
    return dict(report)


def _page_value(page: object, name: str):
    if isinstance(page, dict):
        return page.get(name)
    return getattr(page, name, None)


def _line_value(line: object, name: str):
    if isinstance(line, dict):
        return line.get(name)
    return getattr(line, name, None)


def _rect_0_1000(poly: object, width: float, height: float) -> list[int] | None:
    if not isinstance(poly, (list, tuple)) or len(poly) < 2:
        return None
    xs: list[float] = []
    ys: list[float] = []
    for point in poly:
        if not isinstance(point, (list, tuple)) or len(point) < 2:
            return None
        try:
            xs.append(float(point[0]))
            ys.append(float(point[1]))
        except (TypeError, ValueError):
            return None
    if not xs or not ys:
        return None

    def clamp(value: float) -> int:
        scaled = int(round(value))
        return max(0, min(1000, scaled))

    return [
        clamp(min(xs) / width * 1000),
        clamp(min(ys) / height * 1000),
        clamp(max(xs) / width * 1000),
        clamp(max(ys) / height * 1000),
    ]


def normalize_ocr_word_boxes(ocr_pages: list | None) -> tuple[list[str], list[list[int]] | None]:
    """Split OCR lines into words and scale each line box to 0..1000.

    Words on the same line share that line's box. A missing page size or a missing
    box drops every box. Coordinates are not invented.
    """
    tokens: list[str] = []
    boxes: list[list[int]] = []
    boxes_complete = True
    for page in ocr_pages or []:
        try:
            width = float(_page_value(page, "width"))
            height = float(_page_value(page, "height"))
        except (TypeError, ValueError):
            width = 0.0
            height = 0.0
        if width <= 0 or height <= 0:
            boxes_complete = False
        lines = _page_value(page, "lines") or []
        for line in lines:
            words = [word for word in str(_line_value(line, "text") or "").split() if word]
            if not words:
                continue
            rect = _rect_0_1000(_line_value(line, "bbox"), width, height) if boxes_complete else None
            if rect is None:
                boxes_complete = False
            for word in words:
                tokens.append(word)
                if boxes_complete and rect is not None:
                    boxes.append(rect)
    if not tokens or not boxes_complete or len(tokens) != len(boxes):
        return tokens, None
    return tokens, boxes


def _inspect_dir(local_dir: Path) -> dict:
    report = inspect_local_model(
        local_dir=local_dir,
        hub_fragment="layoutlm",
        missing_weight_reason=LAYOUTLM_WEIGHT_REASON,
        command=LAYOUTLM_COMMAND,
    )
    report["model_id"] = "microsoft/layoutlm-base-uncased"
    return report


def inspect_layoutlm() -> dict:
    """Find local weights without importing transformers or torch.

    The explicit F: directory is preferred. A cache under the user profile is not used.
    """
    for candidate in (LAYOUTLM_IDP_DIR, LAYOUTLM_HF_DIR, LAYOUTLM_DIR):
        if (candidate / "config.json").is_file():
            report = _inspect_dir(candidate)
            if report.get("weights_dir"):
                report["classification_head"] = classification_head_report(Path(str(report["weights_dir"])))
                v3 = LAYOUTLMV3_IDP_DIR
                report["layoutlmv3_weights_dir"] = str(v3) if (v3 / "config.json").is_file() else None
                report["layoutlmv3_classification_head"] = "absent"
                return report
    return _inspect_dir(LAYOUTLM_HF_DIR)


def run_layoutlm(model_dir: str, tokens: list[str], boxes: list[list[int]] | None = None) -> dict:
    """Run a local forward pass only. This function is not called when inspect reports unavailable."""
    blocked = model_load_block("LayoutLM", LAYOUTLM_MIN_FREE_BYTES)
    if blocked:
        return {"status": "unavailable", "executed": False, "text": "", "reason": blocked}
    if not tokens:
        return {
            "status": "not_run",
            "executed": False,
            "text": "",
            "reason": "LayoutLM received no OCR tokens. No text was invented.",
        }
    model_path = Path(model_dir)
    if model_path.drive.upper() != "F:":
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": (
                f"LayoutLM path {model_dir!r} is not on F:. "
                "No weights were loaded and no text was invented."
            ),
        }
    if boxes is None or len(boxes) != len(tokens):
        return {
            "status": "not_run",
            "executed": False,
            "text": "",
            "reason": (
                "LayoutLM received OCR tokens without one box per token. "
                "No boxes were invented and the model was not loaded."
            ),
        }
    pin_huggingface_cache_to_f()
    try:
        from transformers import LayoutLMTokenizerFast  # noqa: F401
    except Exception:
        return _run_layoutlm_with_dl_python(model_dir, tokens, boxes)
    try:
        from ai_engine.document_ai.layoutlm_forward_cli import run_forward

        result = run_forward(model_dir, tokens, boxes)
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"LayoutLM local load failed and no weights were downloaded: {exc}",
        }
    gc.collect()
    return result


def _layoutlm_temp_dir() -> Path:
    configured = os.getenv("IDP_TEMP_DIR", "").strip()
    candidates = [Path(configured)] if configured else []
    candidates.extend([Path(r"D:\IDP-Backup\tmp"), Path(r"D:\IDP-tmp")])
    for candidate in candidates:
        if not str(candidate) or candidate.drive.upper() == "F:":
            continue
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            return candidate
        except OSError:
            continue
    fallback = Path(r"D:\IDP-Backup\tmp")
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def _run_layoutlm_with_dl_python(model_dir: str, tokens: list[str], boxes: list[list[int]]) -> dict:
    """Run LayoutLM in the dl interpreter. The backend interpreter stays free of transformers."""
    if not DL_PYTHON.is_file():
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": (
                "transformers is not installed in this interpreter and "
                f"{DL_PYTHON} is absent. LayoutLM was not started."
            ),
        }
    temp_dir = _layoutlm_temp_dir()
    in_path = temp_dir / "layoutlm_pipeline_in.json"
    out_path = temp_dir / "layoutlm_pipeline_out.json"
    in_path.write_text(
        json.dumps({"model_dir": model_dir, "tokens": tokens, "boxes": boxes}, ensure_ascii=False),
        encoding="utf-8",
    )
    if out_path.exists():
        out_path.unlink()
    command = [str(DL_PYTHON), str(LAYOUTLM_CLI), str(in_path), str(out_path)]
    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=180,
            cwd=str(Path(__file__).resolve().parents[2]),
        )
    except Exception as exc:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"LayoutLM dl process failed: {exc}",
        }
    if not out_path.is_file():
        detail = (completed.stderr or completed.stdout or "no output").strip()
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"LayoutLM dl process wrote no JSON. {detail[:400]}",
        }
    payload = json.loads(out_path.read_text(encoding="utf-8"))
    payload["python"] = str(DL_PYTHON)
    return payload
