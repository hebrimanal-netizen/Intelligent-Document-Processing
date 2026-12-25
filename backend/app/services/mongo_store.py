"""Optional MongoDB persistence for OCR text and extracted JSON.

PostgreSQL remains the source of truth for the application. MongoDB stores a
second copy of real pipeline outputs. Failures are recorded, never invented.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("IDP_MONGO_URI", "mongodb://127.0.0.1:27017")
MONGO_DB = os.getenv("IDP_MONGO_DB", "idp")

_CLIENT = None
_LAST_ERROR: str | None = None


def _client():
    global _CLIENT, _LAST_ERROR
    try:
        from pymongo import MongoClient
    except ImportError as exc:
        _LAST_ERROR = f"pymongo absent: {exc}"
        return None
    if _CLIENT is None:
        _CLIENT = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    return _CLIENT


def mongo_status() -> dict[str, Any]:
    client = _client()
    if client is None:
        return {"available": False, "connected": False, "error": _LAST_ERROR}
    try:
        client.admin.command("ping")
        db = client[MONGO_DB]
        return {
            "available": True,
            "connected": True,
            "database": MONGO_DB,
            "collections": sorted(db.list_collection_names()),
            "error": None,
        }
    except Exception as exc:
        return {"available": True, "connected": False, "error": str(exc)}


def ensure_indexes() -> dict[str, Any]:
    client = _client()
    if client is None:
        raise RuntimeError(_LAST_ERROR or "MongoDB indisponible")
    db = client[MONGO_DB]
    db.ocr_results.create_index("document_id")
    db.ocr_results.create_index([("document_id", 1), ("run_number", 1)], unique=True)
    db.extraction_results.create_index("document_id")
    db.extraction_results.create_index([("document_id", 1), ("run_number", 1)], unique=True)
    db.extraction_results.create_index("document_type")
    return mongo_status()


def store_pipeline_result(
    *,
    document_id: str,
    run_number: int,
    filename: str,
    pipeline_result: dict[str, Any],
) -> dict[str, Any]:
    client = _client()
    if client is None:
        return {"stored": False, "error": _LAST_ERROR}
    try:
        ensure_indexes()
        db = client[MONGO_DB]
        now = datetime.now(timezone.utc)
        ocr_doc = {
            "document_id": document_id,
            "run_number": run_number,
            "filename": filename,
            "ocr_text": str(pipeline_result.get("extracted_text") or ""),
            "ocr": pipeline_result.get("ocr"),
            "stored_at": now,
        }
        extraction_doc = {
            "document_id": document_id,
            "run_number": run_number,
            "filename": filename,
            "document_type": pipeline_result.get("document_type"),
            "extracted_data": pipeline_result.get("extracted_data") or {},
            "classification": pipeline_result.get("classification"),
            "processing_status": pipeline_result.get("processing_status"),
            "stored_at": now,
        }
        db.ocr_results.replace_one(
            {"document_id": document_id, "run_number": run_number},
            ocr_doc,
            upsert=True,
        )
        db.extraction_results.replace_one(
            {"document_id": document_id, "run_number": run_number},
            extraction_doc,
            upsert=True,
        )
        return {"stored": True, "document_id": document_id, "run_number": run_number}
    except Exception as exc:
        logger.exception("mongo_store_failed")
        return {"stored": False, "error": str(exc)}


def read_document_copies(document_id: str) -> dict[str, Any]:
    client = _client()
    if client is None:
        return {"available": False, "error": _LAST_ERROR, "ocr": [], "extraction": []}
    db = client[MONGO_DB]
    ocr = list(db.ocr_results.find({"document_id": document_id}, {"_id": 0}))
    extraction = list(db.extraction_results.find({"document_id": document_id}, {"_id": 0}))
    for item in ocr + extraction:
        stored_at = item.get("stored_at")
        if hasattr(stored_at, "isoformat"):
            item["stored_at"] = stored_at.isoformat()
    return {"available": True, "ocr": ocr, "extraction": extraction}
