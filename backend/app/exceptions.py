"""Application errors mapped to HTTP responses."""

from __future__ import annotations


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, code: str = "app_error") -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class NotFoundError(AppError):
    def __init__(self, message: str = "Document introuvable.") -> None:
        super().__init__(message, status_code=404, code="not_found")


class ConflictError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409, code="conflict")


class PayloadTooLargeError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=413, code="payload_too_large")


class UnsupportedMediaError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=415, code="unsupported_media")


class ForbiddenError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=403, code="forbidden")


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Authentification requise.") -> None:
        super().__init__(message, status_code=401, code="unauthorized")


class TooManyRequestsError(AppError):
    def __init__(self, message: str = "Trop de tentatives. Réessayez plus tard.") -> None:
        super().__init__(message, status_code=429, code="too_many_requests")
