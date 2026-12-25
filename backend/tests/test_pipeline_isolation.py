"""Pipeline isolation: a child crash or low RAM must not invent a result."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.services import pipeline_adapter


def test_low_ram_is_handled_without_starting_ocr(monkeypatch, tmp_path: Path) -> None:
    sample = tmp_path / "sample.pdf"
    sample.write_bytes(b"%PDF-1.4\n")
    monkeypatch.setattr(pipeline_adapter, "free_ram_mb", lambda: 100)
    with pytest.raises(RuntimeError, match="RAM physique libre insuffisante"):
        pipeline_adapter.run_pipeline(str(sample))


def test_native_child_crash_is_reported(monkeypatch, tmp_path: Path) -> None:
    sample = tmp_path / "sample.pdf"
    sample.write_bytes(b"%PDF-1.4\n")
    monkeypatch.setattr(pipeline_adapter, "free_ram_mb", lambda: 4096)

    class FakeCompleted:
        returncode = 3221225477
        stderr = "access violation"
        stdout = ""

    monkeypatch.setattr(pipeline_adapter.subprocess, "run", lambda *args, **kwargs: FakeCompleted())
    with pytest.raises(RuntimeError, match="s'est arrêté brutalement"):
        pipeline_adapter.run_pipeline(str(sample))
