"""Shared checks for local document models. Nothing is downloaded."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

from ai_engine.system_probe import LOW_RAM_BYTES, ram_snapshot, torch_distribution


def _on_drive_f(path: Path) -> bool:
    """True when a path resolves on F:. The user-profile cache on C: is never accepted."""
    try:
        return path.expanduser().resolve(strict=False).drive.upper() == "F:"
    except OSError:
        return False


def pin_huggingface_cache_to_f() -> None:
    """Send Hugging Face cache writes to F: before transformers is imported.

    An empty HF_HOME resolves to the user profile on C:. This only sets process
    variables. It does not create a directory and it does not import transformers.
    """
    idp_models = Path(r"F:\IDP_Models")
    if (idp_models / "Donut" / "cache").is_dir() or (idp_models / "LayoutLMv3" / "cache").is_dir():
        cache_root = idp_models / "LayoutLMv3" / "cache"
        os.environ["HF_HOME"] = str(cache_root)
        os.environ["HUGGINGFACE_HUB_CACHE"] = str(cache_root / "hub")
        os.environ["TRANSFORMERS_CACHE"] = str(cache_root)
        os.environ["TORCH_HOME"] = str(cache_root)
    else:
        os.environ["HF_HOME"] = r"F:\Intelligent-Document-Processing\models\huggingface"
        os.environ["HUGGINGFACE_HUB_CACHE"] = r"F:\Intelligent-Document-Processing\models\huggingface\hub"
        os.environ["TRANSFORMERS_CACHE"] = r"F:\Intelligent-Document-Processing\models\huggingface"
        os.environ["TORCH_HOME"] = r"F:\Intelligent-Document-Processing\models\huggingface"
    os.environ["EASYOCR_MODEL_DIR"] = r"F:\Intelligent-Document-Processing\models\easyocr"
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"


def env_flag(name: str, default: bool = True) -> bool:
    raw = os.getenv(name)
    if raw is None or str(raw).strip() == "":
        return default
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}


def cached_model_dir(local_dir: Path, hub_fragment: str) -> Path | None:
    if (local_dir / "config.json").is_file():
        return local_dir
    roots: list[Path] = []
    hf_home = os.environ.get("HF_HOME")
    if hf_home and _on_drive_f(Path(hf_home)):
        roots.append(Path(hf_home) / "hub")
    for root in roots:
        if not root.is_dir():
            continue
        for child in root.iterdir():
            if hub_fragment.lower() not in child.name.lower() or not child.is_dir():
                continue
            if (child / "config.json").is_file():
                return child
            snapshots = child / "snapshots"
            if not snapshots.is_dir():
                continue
            for snapshot in snapshots.iterdir():
                if (snapshot / "config.json").is_file():
                    return snapshot
    return None


def inspect_local_model(
    *,
    local_dir: Path,
    hub_fragment: str,
    missing_weight_reason: str,
    command: str,
) -> dict:
    reasons: list[str] = []
    if importlib.util.find_spec("transformers") is None:
        reasons.append("transformers is not installed")
    weights = cached_model_dir(local_dir, hub_fragment)
    if weights is None:
        reasons.append("weights are absent")
        reasons.append(missing_weight_reason)
    ram = ram_snapshot()
    free_bytes = ram.get("free_bytes")
    if isinstance(free_bytes, int) and free_bytes < LOW_RAM_BYTES:
        reasons.append(
            f"free RAM is {ram.get('free_gb')} GB, under 1.5 GB, so a transformer model was not started"
        )
    torch_version = torch_distribution()
    gpu_note = None
    if torch_version and "+cpu" in torch_version:
        gpu_note = (
            f"Installed torch build is {torch_version}. No CUDA wheel is installed and no NVIDIA GPU run was started."
        )
    elif torch_version is None:
        reasons.append("torch is not installed")
    if reasons:
        if gpu_note:
            reasons.append(gpu_note)
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": "; ".join(reasons),
            "command": command,
            "weights_dir": None if weights is None else str(weights),
            "ram": ram,
            "torch": torch_version,
        }
    return {
        "status": "ready",
        "executed": False,
        "text": "",
        "reason": "Local weights and transformers are present. The forward pass has not been started by this check.",
        "command": command,
        "weights_dir": str(weights),
        "ram": ram,
        "torch": torch_version,
        "gpu_note": gpu_note,
    }
