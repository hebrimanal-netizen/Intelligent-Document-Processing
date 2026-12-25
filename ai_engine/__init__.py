"""AI document processing module.

Public entry point: process_document(file_path, document_type=None).
The import is lazy so OCR engines can load without pulling extraction/pydantic.
"""

__all__ = ["process_document"]


def __getattr__(name: str):
    if name == "process_document":
        from ai_engine.pipeline import process_document

        return process_document
    raise AttributeError(name)
