"""Validate a document and produce OCR-ready page images."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from ai_engine.config import settings
from ai_engine.preprocessing.image_processor import load_image, process_pil_image
from ai_engine.preprocessing.pdf_processor import render_pdf

logger = logging.getLogger(__name__)


@dataclass
class PreparedPage:
    page_number: int
    image_rgb: np.ndarray
    width: int
    height: int
    skew_angle: float


@dataclass
class PreparedDocument:
    source_path: str
    suffix: str
    pages: list[PreparedPage] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def prepare_document(file_path: str) -> PreparedDocument:
    path = Path(file_path).expanduser().resolve()
    _validate_path(path)
    suffix = path.suffix.lower()
    source_stat = path.stat()
    if suffix == ".pdf":
        rendered, warnings = render_pdf(path)
        pages = []
        for item in rendered:
            processed = process_pil_image(item.image)
            pages.append(
                PreparedPage(
                    page_number=item.page_number,
                    image_rgb=processed.image_rgb,
                    width=processed.width,
                    height=processed.height,
                    skew_angle=processed.skew_angle,
                )
            )
    else:
        processed = process_pil_image(load_image(str(path)))
        warnings = []
        pages = [
            PreparedPage(
                page_number=1,
                image_rgb=processed.image_rgb,
                width=processed.width,
                height=processed.height,
                skew_angle=processed.skew_angle,
            )
        ]
    after = path.stat()
    if (source_stat.st_size, source_stat.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise RuntimeError(f"Preprocessing changed the source file: {path}")
    logger.info("Prepared %s page(s) from %s", len(pages), path.name)
    return PreparedDocument(source_path=str(path), suffix=suffix, pages=pages, warnings=warnings)


def _validate_path(path: Path) -> None:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")
    if path.suffix.lower() not in settings.allowed_suffixes:
        allowed = ", ".join(settings.allowed_suffixes)
        raise ValueError(f"Unsupported file type {path.suffix!r}. Allowed types: {allowed}")
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > settings.max_file_mb:
        raise ValueError(
            f"File is {size_mb:.1f} MB. The limit is {settings.max_file_mb} MB."
        )
