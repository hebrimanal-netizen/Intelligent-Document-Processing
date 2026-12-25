"""LayoutLMv3 analysis service. Production classification stays TF-IDF plus Qwen."""

from __future__ import annotations

import json
import subprocess
import uuid
from pathlib import Path

from ai_engine.document_ai.heavy_lock import acquire_heavy_lock, release_heavy_lock
from ai_engine.system_probe import LAYOUTLM_MIN_FREE_BYTES, model_load_block, ram_snapshot

DL_PYTHON = Path(r"F:\idp-envs\dl\Scripts\python.exe")
CLI = Path(__file__).resolve().parent / "layoutlmv3_cli.py"
WEIGHTS = Path(r"F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlmv3-base\model.safetensors")
HEAD = Path(r"F:\IDP_Models\LayoutLMv3\outputs\layoutlmv3_mean_logreg_recompute.joblib")


def layoutlmv3_status() -> dict:
    return {
        "weights_present": WEIGHTS.is_file(),
        "head_present": HEAD.is_file(),
        "fine_tune": False,
        "integrated_as_production_classifier": False,
        "fallback": "tfidf",
        "ram": ram_snapshot(),
    }


def _page_image(file_path: Path, dest: Path) -> Path:
    suffix = file_path.suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg"}:
        dest.write_bytes(file_path.read_bytes())
        return dest
    import fitz
    from PIL import Image

    doc = fitz.open(file_path)
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    image.save(dest)
    doc.close()
    return dest


def analyze_layoutlmv3(file_path: str) -> dict:
    blocked = model_load_block("LayoutLMv3", LAYOUTLM_MIN_FREE_BYTES)
    if blocked:
        return {"status": "unavailable", "executed": False, "reason": blocked, "fine_tune": False}
    if not WEIGHTS.is_file() or not HEAD.is_file() or not DL_PYTHON.is_file():
        return {
            "status": "unavailable",
            "executed": False,
            "reason": "LayoutLMv3 weights, head, or dl interpreter are missing.",
            "fine_tune": False,
        }
    acquired, lock_detail = acquire_heavy_lock("layoutlmv3")
    if not acquired:
        return {"status": "unavailable", "executed": False, "reason": lock_detail, "fine_tune": False}
    temp = Path(r"D:\IDP-Backup\tmp")
    temp.mkdir(parents=True, exist_ok=True)
    token = uuid.uuid4().hex
    image_path = temp / f"layoutlmv3_{token}.png"
    out_path = temp / f"layoutlmv3_{token}.json"
    try:
        _page_image(Path(file_path), image_path)
        completed = subprocess.run(
            [str(DL_PYTHON), str(CLI), str(image_path), str(out_path)],
            check=False,
            capture_output=True,
            text=True,
            timeout=180,
        )
        if not out_path.is_file():
            detail = (completed.stderr or completed.stdout or "no output").strip()
            return {"status": "unavailable", "executed": False, "reason": detail[:400], "fine_tune": False}
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        payload["status"] = "completed" if payload.get("executed") else "unavailable"
        payload["replaces_tfidf"] = False
        payload["fallback"] = "tfidf"
        return payload
    except Exception as exc:
        return {"status": "unavailable", "executed": False, "reason": str(exc), "fine_tune": False}
    finally:
        release_heavy_lock("layoutlmv3")
        image_path.unlink(missing_ok=True)
        out_path.unlink(missing_ok=True)
