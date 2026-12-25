"""Load backend settings from environment variables and backend/.env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")


def _csv(name: str, default: str) -> tuple[str, ...]:
    raw = os.getenv(name, default)
    return tuple(item.strip() for item in raw.split(",") if item.strip())


def _ollama_host() -> str:
    host = (os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434") or "").strip().rstrip("/")
    if host and "://" not in host:
        host = "http://" + host
    return host or "http://127.0.0.1:11434"


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def _writable_dir(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".idp_write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def resolve_idp_temp_dir() -> Path:
    """Pick a writable temp directory. Prefer D:, never require F:."""
    candidates: list[Path] = []
    configured = os.getenv("IDP_TEMP_DIR", "").strip()
    if configured:
        candidates.append(Path(configured))
    candidates.extend(
        [
            Path(r"D:\IDP-Backup\tmp"),
            Path(r"D:\IDP-tmp"),
            BACKEND_DIR / "storage" / "tmp",
        ]
    )
    for candidate in candidates:
        drive = candidate.drive.upper()
        if drive == "F:":
            continue
        if _writable_dir(candidate):
            return candidate
    fallback = Path(os.getenv("TEMP") or os.getenv("TMP") or str(BACKEND_DIR / "storage" / "tmp"))
    if fallback.drive.upper() == "F:":
        fallback = BACKEND_DIR / "storage" / "tmp"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Intelligent Document Processing API")
    app_env: str = os.getenv("APP_ENV", "development")
    api_host: str = os.getenv("API_HOST", "127.0.0.1")
    api_port: int = _int("API_PORT", 8000)
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:CHANGE_ME@127.0.0.1:5432/idp",
    )
    test_database_url: str = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg2://postgres:CHANGE_ME@127.0.0.1:5432/idp_test",
    )
    storage_dir: Path = Path(
        os.getenv("STORAGE_DIR", str(BACKEND_DIR / "storage"))
    )
    ai_project_root: Path = Path(
        os.getenv("AI_PROJECT_ROOT", str(BACKEND_DIR.parent))
    )
    cors_origins: tuple[str, ...] = _csv(
        "CORS_ORIGINS",
        "http://127.0.0.1:5173,http://localhost:5173,http://127.0.0.1:5174,http://localhost:5174",
    )
    max_file_mb: int = _int("MAX_FILE_MB", 20)
    allowed_extensions: tuple[str, ...] = tuple(
        item.lower() if item.startswith(".") else f".{item.lower()}"
        for item in _csv("ALLOWED_EXTENSIONS", ".pdf,.jpg,.jpeg,.png")
    )
    upload_auto_process: bool = _bool("UPLOAD_AUTO_PROCESS", True)
    ollama_host: str = _ollama_host()
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    pipeline_timeout_seconds: int = _int("PIPELINE_TIMEOUT_SECONDS", 1200)
    pipeline_min_free_mb: int = _int("PIPELINE_MIN_FREE_MB", 900)
    idp_temp_dir: Path = resolve_idp_temp_dir()
    business_classifier_path: Path = Path(
        os.getenv(
            "BUSINESS_CLASSIFIER_PATH",
            r"D:\IDP-Backup\training\business_classifier_final_2026-12-23\business_tfidf_logreg.joblib",
        )
    )
    business_classifier_integration: Path = Path(
        os.getenv(
            "BUSINESS_CLASSIFIER_INTEGRATION",
            r"D:\IDP-Backup\training\business_classifier_integration_2026-12-23\integration_config.json",
        )
    )
    jwt_secret: str = os.getenv("IDP_JWT_SECRET", "").strip()
    jwt_ttl_minutes: int = _int("IDP_JWT_TTL_MINUTES", 480)
    login_max_attempts: int = _int("IDP_LOGIN_MAX_ATTEMPTS", 5)
    login_window_minutes: int = _int("IDP_LOGIN_WINDOW_MINUTES", 15)
    cookie_secure: bool = _bool("IDP_COOKIE_SECURE", False)
    bootstrap_username: str = os.getenv("IDP_BOOTSTRAP_USERNAME", "").strip()
    bootstrap_password: str = os.getenv("IDP_BOOTSTRAP_PASSWORD", "")
    bootstrap_email: str = os.getenv("IDP_BOOTSTRAP_EMAIL", "").strip()

    @property
    def originals_dir(self) -> Path:
        return self.storage_dir / "originals"

    @property
    def tmp_dir(self) -> Path:
        return self.storage_dir / "tmp"

    @property
    def max_file_bytes(self) -> int:
        return self.max_file_mb * 1024 * 1024


settings = Settings()
