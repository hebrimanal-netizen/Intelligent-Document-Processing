"""FastAPI dependencies for authenticated and admin-only routes."""

from __future__ import annotations

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import ForbiddenError, UnauthorizedError
from app.models import User
from app.services.auth import COOKIE_NAME, user_from_token


def _extract_token(request: Request) -> str | None:
    header = request.headers.get("authorization") or request.headers.get("Authorization")
    if header and header.lower().startswith("bearer "):
        token = header.split(" ", 1)[1].strip()
        if token:
            return token
    cookie = request.cookies.get(COOKIE_NAME)
    return cookie.strip() if cookie else None


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = _extract_token(request)
    if not token:
        raise UnauthorizedError()
    return user_from_token(db, token)


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise ForbiddenError("Accès réservé aux administrateurs.")
    return user
