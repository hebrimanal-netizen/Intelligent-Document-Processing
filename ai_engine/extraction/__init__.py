"""Structured extraction."""

__all__ = ["extract_invoice"]


def __getattr__(name: str):
    if name == "extract_invoice":
        from ai_engine.extraction.extraction_service import extract_invoice

        return extract_invoice
    raise AttributeError(name)
