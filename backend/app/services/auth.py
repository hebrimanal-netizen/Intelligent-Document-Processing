"""Authentication, bootstrap of the first administrator, and login throttling."""

from __future__ import annotations

import logging
import re
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.config import settings
from app.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError, TooManyRequestsError, UnauthorizedError
from app.models import LoginAttempt, RevokedToken, User, utcnow
from app.security.passwords import hash_password, verify_password
from app.security.secret import jwt_secret
from app.security.tokens import decode_token, encode_token

logger = logging.getLogger(__name__)

USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,64}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
COOKIE_NAME = "idp_session"


def public_user(user: User) -> dict:
    return {
        "id": str(user.id),
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def validate_username(username: str) -> str:
    value = username.strip()
    if not USERNAME_RE.fullmatch(value):
        raise AppError("Le nom d'utilisateur doit contenir 3 à 64 caractères alphanumériques, point, tiret ou souligné.")
    return value


def validate_email(email: str | None) -> str | None:
    if email is None:
        return None
    value = email.strip().lower()
    if not value:
        return None
    if len(value) > 255 or not EMAIL_RE.fullmatch(value):
        raise AppError("L'adresse e-mail est invalide.")
    return value


def validate_password(password: str) -> str:
    if len(password) < 10 or len(password) > 128:
        raise AppError("Le mot de passe doit contenir entre 10 et 128 caractères.")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise AppError("Le mot de passe doit contenir au moins une lettre et un chiffre.")
    return password


def validate_role(role: str) -> str:
    value = (role or "").strip().lower()
    if value not in {"admin", "user"}:
        raise AppError("Le rôle doit être admin ou user.")
    return value


def find_user(db: Session, identifier: str) -> User | None:
    needle = identifier.strip()
    if not needle:
        return None
    lowered = needle.lower()
    return db.scalar(
        select(User).where(
            or_(func.lower(User.username) == lowered, func.lower(User.email) == lowered)
        )
    )


def _window_start() -> datetime:
    return utcnow() - timedelta(minutes=settings.login_window_minutes)


def recent_failures(db: Session, identifier: str, ip_address: str | None) -> int:
    start = _window_start()
    ident_count = db.scalar(
        select(func.count()).select_from(LoginAttempt).where(
            LoginAttempt.identifier == identifier.lower(),
            LoginAttempt.success.is_(False),
            LoginAttempt.created_at >= start,
        )
    ) or 0
    ip_count = 0
    if ip_address:
        ip_count = db.scalar(
            select(func.count()).select_from(LoginAttempt).where(
                LoginAttempt.ip_address == ip_address,
                LoginAttempt.success.is_(False),
                LoginAttempt.created_at >= start,
            )
        ) or 0
    return max(int(ident_count), int(ip_count))


def record_attempt(db: Session, identifier: str, ip_address: str | None, success: bool) -> None:
    db.add(
        LoginAttempt(
            identifier=identifier.lower()[:255],
            ip_address=(ip_address or "")[:64] or None,
            success=success,
        )
    )


def issue_token(user: User) -> tuple[str, dict]:
    now = int(datetime.now(timezone.utc).timestamp())
    ttl = max(5, settings.jwt_ttl_minutes) * 60
    payload = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "jti": uuid.uuid4().hex,
        "iat": now,
        "exp": now + ttl,
    }
    return encode_token(payload, jwt_secret()), payload


def authenticate(db: Session, identifier: str, password: str, ip_address: str | None) -> tuple[User, str]:
    ident = identifier.strip()
    if not ident or not password:
        raise AppError("L'identifiant et le mot de passe sont obligatoires.")
    if len(ident) > 255 or len(password) > 128:
        raise AppError("Identifiants incorrects.", status_code=401, code="invalid_credentials")

    if recent_failures(db, ident, ip_address) >= settings.login_max_attempts:
        record_attempt(db, ident, ip_address, False)
        db.commit()
        raise TooManyRequestsError()

    user = find_user(db, ident)
    now = utcnow()
    if user and user.locked_until and user.locked_until > now:
        record_attempt(db, ident, ip_address, False)
        db.commit()
        raise TooManyRequestsError("Compte temporairement verrouillé. Réessayez plus tard.")

    valid = bool(user and user.is_active and verify_password(password, user.password_hash))
    if not valid:
        record_attempt(db, ident, ip_address, False)
        if user:
            user.failed_attempts = int(user.failed_attempts or 0) + 1
            if user.failed_attempts >= settings.login_max_attempts:
                user.locked_until = now + timedelta(minutes=settings.login_window_minutes)
        db.commit()
        raise UnauthorizedError("Identifiants incorrects.")

    assert user is not None
    user.failed_attempts = 0
    user.locked_until = None
    record_attempt(db, ident, ip_address, True)
    token, _payload = issue_token(user)
    db.commit()
    db.refresh(user)
    return user, token


def revoke_token(db: Session, token: str) -> None:
    try:
        payload = decode_token(token, jwt_secret())
    except ValueError:
        return
    jti = str(payload.get("jti") or "")
    exp = payload.get("exp")
    if not jti or not isinstance(exp, int):
        return
    existing = db.get(RevokedToken, jti)
    if existing is None:
        db.add(RevokedToken(jti=jti, expires_at=datetime.fromtimestamp(exp, tz=timezone.utc)))
        db.commit()


def user_from_token(db: Session, token: str) -> User:
    try:
        payload = decode_token(token, jwt_secret())
    except ValueError as exc:
        raise UnauthorizedError(str(exc) if str(exc) else "Session invalide.") from exc
    jti = str(payload.get("jti") or "")
    if jti and db.get(RevokedToken, jti) is not None:
        raise UnauthorizedError("Session révoquée. Reconnectez-vous.")
    try:
        user_id = uuid.UUID(str(payload.get("sub")))
    except ValueError as exc:
        raise UnauthorizedError("Session invalide.") from exc
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("Compte inactif ou introuvable.")
    return user


def create_user(
    db: Session,
    *,
    username: str,
    password: str,
    role: str,
    email: str | None = None,
) -> User:
    username = validate_username(username)
    email = validate_email(email)
    password = validate_password(password)
    role = validate_role(role)
    if find_user(db, username) or (email and find_user(db, email)):
        raise ConflictError("Un compte existe déjà avec cet identifiant ou cet e-mail.")
    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def list_users(db: Session) -> list[User]:
    return list(db.scalars(select(User).order_by(User.created_at.asc())))


def _active_admin_count(db: Session) -> int:
    return int(
        db.scalar(
            select(func.count()).select_from(User).where(User.role == "admin", User.is_active.is_(True))
        )
        or 0
    )


def delete_user(db: Session, user_id: uuid.UUID, actor: User, confirm: bool) -> dict:
    if not confirm:
        raise ForbiddenError("La suppression d'un compte exige confirm=true.")
    target = db.get(User, user_id)
    if target is None:
        raise NotFoundError("Compte introuvable.")
    remaining_admins = _active_admin_count(db)
    target_is_active_admin = target.role == "admin" and target.is_active
    if target_is_active_admin and remaining_admins <= 1:
        raise ForbiddenError("Impossible de supprimer le dernier administrateur.")
    if target.id == actor.id and target_is_active_admin and remaining_admins <= 1:
        raise ForbiddenError("Impossible de supprimer son propre compte si cela laisse l'application sans administrateur.")
    payload = {"id": str(target.id), "username": target.username, "deleted": True}
    db.delete(target)
    db.commit()
    logger.info("auth_user_deleted", extra={"username": payload["username"]})
    return payload


def ensure_bootstrap_admin(db: Session) -> None:
    existing = db.scalar(select(func.count()).select_from(User)) or 0
    username = settings.bootstrap_username
    password = settings.bootstrap_password
    if existing:
        logger.info("auth_bootstrap_skipped_users_exist")
        return
    if not username or not password:
        logger.info("auth_bootstrap_skipped_missing_credentials")
        return
    try:
        create_user(
            db,
            username=username,
            password=password,
            role="admin",
            email=settings.bootstrap_email or None,
        )
        logger.info("auth_bootstrap_admin_created")
    except AppError:
        logger.exception("auth_bootstrap_failed")
        db.rollback()
