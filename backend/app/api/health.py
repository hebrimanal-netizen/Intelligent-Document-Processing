"""Health endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import HealthResponse
from app.services.health import health_payload

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=HealthResponse, summary="État du backend")
def get_health(db: Session = Depends(get_db)) -> dict:
    return health_payload(db)
