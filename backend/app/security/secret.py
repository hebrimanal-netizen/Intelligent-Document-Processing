"""Load or create the local JWT secret. Never log the value."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

from app.config import BACKEND_DIR, settings

SECRET_FILE = BACKEND_DIR / ".jwt_secret"


def jwt_secret() -> str:
    configured = (settings.jwt_secret or os.getenv("IDP_JWT_SECRET") or "").strip()
    if configured:
        return configured
    if SECRET_FILE.is_file():
        stored = SECRET_FILE.read_text(encoding="utf-8").strip()
        if stored:
            return stored
    generated = secrets.token_urlsafe(48)
    SECRET_FILE.write_text(generated, encoding="utf-8")
    try:
        os.chmod(SECRET_FILE, 0o600)
    except OSError:
        pass
    return generated
