"""Load the 3-class TF-IDF checkpoint once. invoice is not predicted by this model."""

from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import Any

from ai_engine.classification.preprocess import MAX_CHARS, prepare_inference_text

logger = logging.getLogger(__name__)

DEFAULT_CHECKPOINT = Path(
    r"D:\IDP-Backup\training\business_classifier_final_2026-12-23\business_tfidf_logreg.joblib"
)
DEFAULT_INTEGRATION = Path(
    r"D:\IDP-Backup\training\business_classifier_integration_2026-12-23\integration_config.json"
)
EXPECTED_SHA256 = "307d2b125dcd2915e37ed52a76404472610186b4cf219dd7208597c7b815e2b4"
MODEL_VERSION = "business_tfidf_logreg_2026-12-23"
TRAINED_LABELS = ("contract", "form", "administrative")
MIN_CHARS = 40
MIN_NNZ = 8

_BUNDLE: dict[str, Any] | None = None
_LOAD_ERROR: str | None = None
_LOAD_COUNT = 0


def checkpoint_path() -> Path:
    raw = os.getenv("BUSINESS_CLASSIFIER_PATH", "").strip()
    return Path(raw) if raw else DEFAULT_CHECKPOINT


def integration_config_path() -> Path:
    raw = os.getenv("BUSINESS_CLASSIFIER_INTEGRATION", "").strip()
    return Path(raw) if raw else DEFAULT_INTEGRATION


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_integration_config() -> dict[str, Any]:
    path = integration_config_path()
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("business_classifier_integration_unreadable: %s", exc)
        return {}
    return payload if isinstance(payload, dict) else {}


def load_business_classifier() -> dict[str, Any]:
    """Load the checkpoint once per process. Later calls reuse the same object."""
    global _BUNDLE, _LOAD_ERROR, _LOAD_COUNT
    if _BUNDLE is not None:
        return _BUNDLE
    path = checkpoint_path()
    if not path.is_file():
        _LOAD_ERROR = f"Checkpoint introuvable: {path}"
        raise FileNotFoundError(_LOAD_ERROR)
    import joblib

    loaded = joblib.load(path)
    if not isinstance(loaded, dict) or "pipeline" not in loaded:
        _LOAD_ERROR = "Le checkpoint ne contient pas de pipeline sklearn."
        raise RuntimeError(_LOAD_ERROR)
    labels = list(loaded.get("labels") or [])
    if labels != list(TRAINED_LABELS):
        _LOAD_ERROR = f"Labels inattendus dans le checkpoint: {labels}"
        raise RuntimeError(_LOAD_ERROR)
    if loaded.get("invoice_trained") is True:
        _LOAD_ERROR = "Le checkpoint declare invoice_trained=true, ce qui est faux pour ce fichier."
        raise RuntimeError(_LOAD_ERROR)
    digest = _sha256_file(path)
    integration = _read_integration_config()
    threshold = integration.get("unknown_threshold")
    if threshold is None:
        threshold = os.getenv("BUSINESS_CLASSIFIER_THRESHOLD")
    if threshold is None:
        # Checkpoint stores 0.0, which is not used. A sidecar or env value is required
        # after calibration. 0.55 is a documented fallback, not the training threshold.
        threshold = 0.55
    threshold = float(threshold)
    if threshold <= 0.0:
        raise RuntimeError(
            "Le seuil unknown 0.0 du checkpoint n'est pas utilise. "
            "Fournir un seuil calibre dans integration_config.json."
        )
    _BUNDLE = {
        "pipeline": loaded["pipeline"],
        "labels": labels,
        "max_chars": int(loaded.get("max_chars") or MAX_CHARS),
        "invoice_trained": False,
        "checkpoint_unknown_threshold": loaded.get("unknown_threshold"),
        "unknown_threshold": threshold,
        "min_chars": int(integration.get("min_chars") or MIN_CHARS),
        "min_nnz": int(integration.get("min_nnz") or MIN_NNZ),
        "path": str(path),
        "sha256": digest,
        "sha256_matches_training": digest == EXPECTED_SHA256,
        "model_version": str(integration.get("model_version") or MODEL_VERSION),
        "classes_trained": list(TRAINED_LABELS),
    }
    _LOAD_COUNT += 1
    _LOAD_ERROR = None
    logger.info(
        "business_classifier_loaded",
        extra={
            "path": str(path),
            "sha256": digest,
            "threshold": threshold,
            "load_count": _LOAD_COUNT,
        },
    )
    return _BUNDLE


def classifier_status() -> dict[str, Any]:
    try:
        bundle = load_business_classifier()
    except Exception as exc:
        return {
            "loaded": False,
            "invoice_trained": False,
            "error": str(exc),
            "path": str(checkpoint_path()),
            "model_version": MODEL_VERSION,
        }
    return {
        "loaded": True,
        "invoice_trained": False,
        "path": bundle["path"],
        "sha256": bundle["sha256"],
        "sha256_matches_training": bundle["sha256_matches_training"],
        "model_version": bundle["model_version"],
        "classes_trained": bundle["classes_trained"],
        "unknown_threshold": bundle["unknown_threshold"],
        "checkpoint_unknown_threshold": bundle["checkpoint_unknown_threshold"],
        "min_chars": bundle["min_chars"],
        "min_nnz": bundle["min_nnz"],
        "load_count": _LOAD_COUNT,
        "error": _LOAD_ERROR,
    }


def predict_business_type(ocr_text: str) -> dict[str, Any]:
    """Score OCR text. Never returns invoice. unknown is a refusal."""
    prepared = prepare_inference_text(ocr_text)
    result: dict[str, Any] = {
        "model_version": MODEL_VERSION,
        "invoice_trained": False,
        "prepared_chars": len(prepared),
        "predicted": None,
        "score": None,
        "accepted": False,
        "label": "unknown",
        "ood": False,
        "reason": None,
        "probabilities": None,
        "nnz": None,
        "threshold": None,
    }
    try:
        bundle = load_business_classifier()
    except Exception as exc:
        result["reason"] = f"Classifieur metier indisponible: {exc}"
        return result
    result["model_version"] = bundle["model_version"]
    result["threshold"] = bundle["unknown_threshold"]
    result["checkpoint_sha256"] = bundle["sha256"]
    if len(prepared) < bundle["min_chars"]:
        result["ood"] = True
        result["reason"] = (
            f"Texte prepare trop court ({len(prepared)} caracteres, minimum {bundle['min_chars']})."
        )
        return result
    pipeline = bundle["pipeline"]
    vector = pipeline.named_steps["tfidf"].transform([prepared])
    nnz = int(vector.nnz)
    result["nnz"] = nnz
    proba = pipeline.predict_proba([prepared])[0]
    classes = [str(item) for item in pipeline.named_steps["clf"].classes_]
    ranked = sorted(
        ((classes[i], float(proba[i])) for i in range(len(classes))),
        key=lambda item: item[1],
        reverse=True,
    )
    predicted, score = ranked[0]
    result["predicted"] = predicted
    result["score"] = score
    result["probabilities"] = {name: float(proba[i]) for i, name in enumerate(classes)}
    if nnz < bundle["min_nnz"]:
        result["ood"] = True
        result["reason"] = (
            f"Document hors distribution: {nnz} n-grammes TF-IDF connus, minimum {bundle['min_nnz']}."
        )
        return result
    if predicted not in TRAINED_LABELS:
        result["reason"] = f"Label modele inattendu: {predicted}."
        return result
    if score < bundle["unknown_threshold"]:
        result["reason"] = (
            f"Confiance {score:.4f} sous le seuil {bundle['unknown_threshold']:.4f}."
        )
        return result
    result["accepted"] = True
    result["label"] = predicted
    result["reason"] = None
    return result
