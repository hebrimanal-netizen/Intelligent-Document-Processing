"""Login, session, profile and administrator user management."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User
from app.security.deps import get_current_user, require_admin
from app.services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class CreateUserRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=10, max_length=128)
    role: str = Field(default="user")
    email: str | None = Field(default=None, max_length=255)


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=auth_service.COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=max(5, settings.jwt_ttl_minutes) * 60,
        path="/",
    )


def _clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=auth_service.COOKIE_NAME, path="/")


@router.post("/login", summary="Connexion")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    ip_address = request.client.host if request.client else None
    user, token = auth_service.authenticate(db, payload.identifier, payload.password, ip_address)
    _set_session_cookie(response, token)
    return {"user": auth_service.public_user(user), "token": token, "expires_in": settings.jwt_ttl_minutes * 60}


@router.post("/logout", summary="Déconnexion")
def logout(request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    token = None
    header = request.headers.get("authorization")
    if header and header.lower().startswith("bearer "):
        token = header.split(" ", 1)[1].strip()
    if not token:
        token = request.cookies.get(auth_service.COOKIE_NAME)
    if token:
        auth_service.revoke_token(db, token)
    _clear_session_cookie(response)
    return {"ok": True}


@router.get("/me", summary="Profil de la session")
def me(user: User = Depends(get_current_user)) -> dict:
    return {"user": auth_service.public_user(user)}


@router.get("/users", summary="Lister les comptes")
def users(_admin: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    items = [auth_service.public_user(item) for item in auth_service.list_users(db)]
    return {"items": items, "total": len(items)}


@router.post("/users", summary="Créer un compte", status_code=201)
def create_account(
    payload: CreateUserRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    user = auth_service.create_user(
        db,
        username=payload.username,
        password=payload.password,
        role=payload.role,
        email=payload.email,
    )
    return {"user": auth_service.public_user(user)}


@router.delete("/users/{user_id}", summary="Supprimer un compte")
def delete_account(
    user_id: UUID,
    confirm: bool = Query(default=False),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    return auth_service.delete_user(db, user_id, admin, confirm)
