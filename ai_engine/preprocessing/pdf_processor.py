"""Render PDF pages to images without modifying the source file."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from ai_engine.config import settings


@dataclass(frozen=True)
class RenderedPage:
    page_number: int
    image: Image.Image


def render_pdf(path: Path, page_limit: int | None = None) -> tuple[list[RenderedPage], list[str]]:
    """Rasterize up to page_limit pages. The PDF on disk is only opened for reading.

    When page_limit is omitted, settings.max_pages is used. That value is already
    the positive default when the environment value was omitted, zero, or invalid.
    A direct zero or negative page_limit renders no page rather than the whole file.
    """
    import pymupdf

    warnings: list[str] = []
    document = pymupdf.open(path)
    try:
        if getattr(document, "is_encrypted", False):
            raise ValueError("Encrypted PDF files are not supported")
        page_count = int(document.page_count)
        if page_count <= 0:
            raise ValueError("PDF has no pages")
        if page_limit is None:
            limit = settings.max_pages
            if settings.max_pages_warning:
                warnings.append(settings.max_pages_warning)
        elif page_limit <= 0:
            warnings.append(
                f"Page limit {page_limit} is not positive. No page was rendered from a {page_count}-page PDF."
            )
            return [], warnings
        else:
            limit = page_limit
        limit = min(page_count, limit)
        if page_count > limit:
            warnings.append(f"PDF has {page_count} pages. Only the first {limit} were rendered.")
        rendered: list[RenderedPage] = []
        for index in range(limit):
            page = document.load_page(index)
            pixmap = page.get_pixmap(dpi=settings.pdf_dpi, alpha=False)
            if pixmap.n == 1:
                mode = "L"
            elif pixmap.n == 4:
                mode = "RGBA"
            else:
                mode = "RGB"
            image = Image.frombytes(mode, (pixmap.width, pixmap.height), pixmap.samples)
            rendered.append(RenderedPage(page_number=index + 1, image=image))
        return rendered, warnings
    finally:
        document.close()
