"""HS256 JWT helpers. The signing secret stays on the server."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def encode_token(payload: dict[str, Any], secret: str) -> str:
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    body = _b64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header}.{body}".encode("ascii")
    signature = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header}.{body}.{_b64url(signature)}"


def decode_token(token: str, secret: str) -> dict[str, Any]:
    try:
        header_b64, body_b64, signature_b64 = token.split(".")
        signing_input = f"{header_b64}.{body_b64}".encode("ascii")
        expected = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
        actual = _b64url_decode(signature_b64)
        if not hmac.compare_digest(expected, actual):
            raise ValueError("Jeton invalide.")
        payload = json.loads(_b64url_decode(body_b64).decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("Jeton invalide.")
        exp = payload.get("exp")
        if not isinstance(exp, int) or exp < int(time.time()):
            raise ValueError("Session expirée.")
        return payload
    except ValueError as exc:
        message = str(exc)
        if message in {"Jeton invalide.", "Session expirée."}:
            raise
        raise ValueError("Jeton invalide.") from exc
    except (json.JSONDecodeError, UnicodeDecodeError, TypeError, IndexError) as exc:
        raise ValueError("Jeton invalide.") from exc
