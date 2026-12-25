"""FastAPI application for Intelligent Document Processing."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.documents import router as documents_router
from app.api.health import router as health_router
from app.api.models import router as models_router
from app.api.tasks import router as tasks_router
from app.api.workflows import router as workflows_router
from app.services.auth import ensure_bootstrap_admin
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.exceptions import AppError
from app.logging_config import configure_logging
from app.services.documents import recover_interrupted_processing
from app.services.pipeline_adapter import _prepare_environment
from app.services.storage import ensure_storage

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Backend IDP. Upload PDF/PNG/JPG, traitement par le pipeline IA local "
        "(EasyOCR, Qwen via Ollama, YAKE), persistance PostgreSQL, revue humaine "
        "et statistiques. Les résultats IA ne sont jamais simulés."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(dashboard_router)
app.include_router(workflows_router)
app.include_router(tasks_router)
app.include_router(models_router)


@app.on_event("startup")
def on_startup() -> None:
    ensure_storage()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        recover_interrupted_processing(db)
        ensure_bootstrap_admin(db)
    finally:
        db.close()
    try:
        from app.services.mongo_store import ensure_indexes, mongo_status

        if mongo_status().get("connected"):
            ensure_indexes()
    except Exception:
        logger.exception("mongodb_startup_skipped")
    classifier_status = {"loaded": False}
    try:
        _prepare_environment()
        from ai_engine.classification.business_classifier import (
            classifier_status as read_classifier_status,
            load_business_classifier,
        )

        load_business_classifier()
        classifier_status = read_classifier_status()
    except Exception as exc:
        classifier_status = {"loaded": False, "error": str(exc), "invoice_trained": False}
        logger.exception("business_classifier_startup_failed")
    logger.info(
        "backend_started",
        extra={"storage": str(settings.storage_dir), "business_classifier": classifier_status},
    )


@app.exception_handler(AppError)
async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "code": exc.code},
    )


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"detail": detail})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": "Requête invalide.", "code": "validation_error", "errors": exc.errors()},
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(_request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_error")
    return JSONResponse(
        status_code=500,
        content={"detail": "Erreur interne du backend.", "code": "internal_error"},
    )
