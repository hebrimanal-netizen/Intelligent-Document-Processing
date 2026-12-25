"""Local disk storage for original documents."""

from __future__ import annotations

import logging
from pathlib import Path
from uuid import UUID

from app.config import settings
from app.exceptions import AppError, NotFoundError
from app.security.files import resolve_stored_path

logger = logging.getLogger(__name__)


def ensure_storage() -> None:
    settings.originals_dir.mkdir(parents=True, exist_ok=True)
    settings.tmp_dir.mkdir(parents=True, exist_ok=True)


def save_original(document_id: UUID, stored_filename: str, content: bytes) -> Path:
    ensure_storage()
    folder = settings.originals_dir / str(document_id)
    folder.mkdir(parents=True, exist_ok=True)
    destination = (folder / stored_filename).resolve()
    try:
        destination.relative_to(settings.originals_dir.resolve())
    except ValueError as exc:
        raise AppError("Chemin de stockage dangereux.", status_code=400, code="invalid_path") from exc
    destination.write_bytes(content)
    logger.info("stored_original", extra={"document_id": str(document_id), "path": str(destination)})
    return destination


def read_original(storage_path: str) -> Path:
    path = resolve_stored_path(storage_path)
    if not path.is_file():
        raise NotFoundError("Le fichier original est introuvable sur le disque.")
    return path


def delete_original(storage_path: str) -> None:
    path = resolve_stored_path(storage_path)
    if path.is_file():
        path.unlink()
    folder = path.parent
    if folder.is_dir() and folder != settings.originals_dir.resolve() and not any(folder.iterdir()):
        folder.rmdir()
