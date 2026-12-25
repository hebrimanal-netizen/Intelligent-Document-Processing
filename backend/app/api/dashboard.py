"""Dashboard statistics from PostgreSQL."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import DashboardStats
from app.security.deps import get_current_user
from app.services.dashboard import dashboard_stats

router = APIRouter(tags=["dashboard"], dependencies=[Depends(get_current_user)])


@router.get("/api/dashboard/stats", response_model=DashboardStats, summary="Statistiques du tableau de bord")
def get_dashboard_stats(db: Session = Depends(get_db)) -> dict:
    return dashboard_stats(db)
