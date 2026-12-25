"""Strict upload validation: names, size, extension, and magic bytes."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from app.config import settings
from app.exceptions import AppError, PayloadTooLargeError, UnsupportedMediaError

SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")

MAGIC_SIGNATURES: dict[str, tuple[bytes, ...]] = {
    ".pdf": (b"%PDF",),
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
}

MIME_BY_EXTENSION = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}

BLOCKED_SIGNATURES = (
    b"MZ",
    b"\x7fELF",
    b"PK\x03\x04",
)


def sanitize_filename(filename: str | None) -> str:
    raw = Path(filename or "document").name
    cleaned = SAFE_NAME.sub("_", raw).strip("._")
    if not cleaned:
        cleaned = "document"
    return cleaned[:180]


def extension_of(filename: str) -> str:
    return Path(filename).suffix.lower()


def detect_mime(extension: str) -> str:
    mime = MIME_BY_EXTENSION.get(extension)
    if mime is None:
        raise UnsupportedMediaError(
            f"Extension {extension or '(aucune)'} refusée. Formats acceptés : PDF, PNG, JPG."
        )
    return mime


def validate_extension(filename: str) -> str:
    extension = extension_of(filename)
    if extension not in settings.allowed_extensions:
        allowed = ", ".join(settings.allowed_extensions)
        raise UnsupportedMediaError(
            f"Type de fichier refusé ({extension or 'sans extension'}). Formats acceptés : {allowed}."
        )
    return extension


def validate_size(size_bytes: int) -> None:
    if size_bytes <= 0:
        raise AppError("Le fichier est vide.", status_code=400, code="empty_file")
    if size_bytes > settings.max_file_bytes:
        raise PayloadTooLargeError(
            f"Fichier trop volumineux ({size_bytes} octets). Limite : {settings.max_file_mb} Mo."
        )


def validate_magic(content: bytes, extension: str) -> None:
    header = content[:16]
    for blocked in BLOCKED_SIGNATURES:
        if header.startswith(blocked):
            raise UnsupportedMediaError("Le contenu du fichier ne correspond pas à un document autorisé.")
    signatures = MAGIC_SIGNATURES.get(extension, ())
    if not signatures or not any(content.startswith(signature) for signature in signatures):
        raise UnsupportedMediaError(
            "La signature du fichier ne correspond pas à l'extension déclarée."
        )


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _allowed_original_roots() -> list[Path]:
    roots = [settings.originals_dir.resolve()]
    historical = Path(r"F:\Intelligent-Document-Processing\backend\storage\originals")
    if historical.exists():
        roots.append(historical.resolve())
    return roots


def resolve_stored_path(storage_path: str) -> Path:
    """Resolve a stored path and refuse any escape from the storage roots."""
    path = Path(storage_path).resolve()
    for root in _allowed_original_roots():
        try:
            path.relative_to(root)
            return path
        except ValueError:
            continue
    raise AppError("Chemin de stockage invalide.", status_code=400, code="invalid_path")

