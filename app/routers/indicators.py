from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    IndicatorResponse,
    IndicatorSeriesResponse,
    IndicatorStatsResponse,
)
from app.services import indicators as indicator_service

router = APIRouter(prefix="/indicadores", tags=["Indicadores"])


@router.get("", response_model=list[IndicatorResponse])
def list_indicators(db: Session = Depends(get_db)) -> list[IndicatorResponse]:
    return indicator_service.get_all_indicators(db)


@router.get("/{codigo}/valores", response_model=IndicatorSeriesResponse)
def list_indicator_values(
    codigo: str,
    desde: date | None = Query(default=None, description="Fecha inicio (YYYY-MM-DD)"),
    hasta: date | None = Query(default=None, description="Fecha término (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> IndicatorSeriesResponse:
    return indicator_service.get_indicator_values(db, codigo, desde, hasta)


@router.get("/{codigo}/estadisticas", response_model=IndicatorStatsResponse)
def read_indicator_stats(
    codigo: str,
    desde: date | None = Query(default=None, description="Fecha inicio (YYYY-MM-DD)"),
    hasta: date | None = Query(default=None, description="Fecha término (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
) -> IndicatorStatsResponse:
    return indicator_service.get_indicator_stats(db, codigo, desde, hasta)
