"""Structured OCR output. Values come from an OCR engine, never from placeholders."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class OCRLine:
    text: str
    confidence: float
    bbox: list[list[float]]


@dataclass
class OCRPage:
    page_number: int
    width: int
    height: int
    lines: list[OCRLine] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(line.text for line in self.lines if line.text.strip())

    @property
    def mean_confidence(self) -> float | None:
        if not self.lines:
            return None
        return sum(line.confidence for line in self.lines) / len(self.lines)


@dataclass
class OCRResult:
    engine: str
    pages: list[OCRPage] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def full_text(self) -> str:
        parts = [page.text.strip() for page in self.pages if page.text.strip()]
        return "\n\n".join(parts)

    def to_dict(self) -> dict:
        pages = []
        for page in self.pages:
            payload = asdict(page)
            payload["text"] = page.text
            payload["mean_confidence"] = page.mean_confidence
            pages.append(payload)
        return {
            "engine": self.engine,
            "page_count": len(self.pages),
            "full_text": self.full_text,
            "pages": pages,
            "errors": list(self.errors),
        }
