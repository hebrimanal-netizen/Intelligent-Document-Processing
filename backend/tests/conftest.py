"""Test fixtures. The test database is PostgreSQL idp_test."""

from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
os.environ.setdefault("STORAGE_DIR", str(BACKEND_DIR / "storage" / "test"))
os.environ["UPLOAD_AUTO_PROCESS"] = "false"

from app.config import settings  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app import models  # noqa: F401,E402
from app.models import User  # noqa: E402
from app.security.deps import get_current_user, require_admin  # noqa: E402
import uuid  # noqa: E402

TEST_ADMIN = User(
    id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
    username="test-admin",
    email=None,
    password_hash="unused",
    role="admin",
    is_active=True,
)

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", settings.test_database_url)
PRODUCTION_DATABASE_NAMES = {"idp"}
ALLOWED_TEST_DATABASE_NAMES = {"idp_test"}


def _database_name(url: str) -> str:
    return url.rsplit("/", 1)[-1].split("?")[0].strip().lower()


def assert_safe_test_database(url: str) -> str:
    """Refuse production idp. Tests may touch only idp_test, and never drop_all."""
    name = _database_name(url)
    if name in PRODUCTION_DATABASE_NAMES or name != "idp_test":
        raise RuntimeError(
            f"Refusing test database {name!r}. Production idp is never dropped or truncated. "
            "Use postgresql .../idp_test only."
        )
    if name not in ALLOWED_TEST_DATABASE_NAMES:
        raise RuntimeError(f"Unexpected test database {name!r}.")
    return name


assert_safe_test_database(TEST_DATABASE_URL)


@pytest.fixture(scope="session")
def engine():
    assert_safe_test_database(TEST_DATABASE_URL)
    engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True, future=True)
    with engine.connect() as connection:
        current = connection.execute(text("SELECT current_database()")).scalar()
        if str(current).lower() != "idp_test":
            engine.dispose()
            raise RuntimeError(f"Connected to {current!r}, expected idp_test. Production was not touched.")
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture()
def db(engine) -> Generator[Session, None, None]:
    SessionTesting = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    session = SessionTesting()
    try:
        yield session
    finally:
        session.close()
        with engine.begin() as connection:
            current = connection.execute(text("SELECT current_database()")).scalar()
            if str(current).lower() != "idp_test":
                raise RuntimeError(f"Refusing TRUNCATE on {current!r}. Production idp was not touched.")
            connection.execute(
                text(
                    "TRUNCATE revoked_tokens, login_attempts, users, notifications, field_corrections, extracted_fields, processing_logs, processing_results, documents CASCADE"
                )
            )


@pytest.fixture()
def client(engine, db) -> Generator[TestClient, None, None]:
    SessionTesting = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    def override_get_db() -> Generator[Session, None, None]:
        session = SessionTesting()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: TEST_ADMIN
    app.dependency_overrides[require_admin] = lambda: TEST_ADMIN
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def fixtures_dir() -> Path:
    return Path(settings.ai_project_root) / "tests" / "ai" / "fixtures"
