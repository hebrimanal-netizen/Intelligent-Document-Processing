"""Text and invoice field cleaning."""

__all__ = ["clean_invoice"]


def __getattr__(name: str):
    if name == "clean_invoice":
        from ai_engine.cleaning.validation_service import clean_invoice

        return clean_invoice
    raise AttributeError(name)
