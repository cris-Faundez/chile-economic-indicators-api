from datetime import date
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models import Indicator, IndicatorValue
from app.schemas import (
    IndicatorSeriesResponse,
    IndicatorStatsResponse,
    IndicatorValueResponse,
)


def validate_date_range(desde: date | None, hasta: date | None) -> None:
    if desde and hasta and desde > hasta:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El parámetro 'desde' no puede ser posterior a 'hasta'.",
        )


def get_all_indicators(db: Session) -> list[Indicator]:
    stmt = select(Indicator).order_by(Indicator.id.asc())
    return list(db.scalars(stmt).all())


def get_indicator_by_code(db: Session, codigo: str) -> Indicator:
    stmt = select(Indicator).where(Indicator.codigo == codigo.lower())
    indicator = db.scalar(stmt)
    if not indicator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Indicador '{codigo}' no encontrado.",
        )
    return indicator


def get_indicator_values(
    db: Session, codigo: str, desde: date | None = None, hasta: date | None = None
) -> IndicatorSeriesResponse:
    validate_date_range(desde, hasta)
    indicator = get_indicator_by_code(db, codigo)

    stmt = select(IndicatorValue).where(IndicatorValue.indicador_id == indicator.id)
    if desde:
        stmt = stmt.where(IndicatorValue.fecha >= desde)
    if hasta:
        stmt = stmt.where(IndicatorValue.fecha <= hasta)
    stmt = stmt.order_by(IndicatorValue.fecha.asc())

    rows = db.scalars(stmt).all()
    return IndicatorSeriesResponse(
        codigo=indicator.codigo,
        nombre=indicator.nombre,
        unidad_medida=indicator.unidad_medida,
        valores=[
            IndicatorValueResponse(fecha=row.fecha, valor=float(row.valor))
            for row in rows
        ],
    )


def get_indicator_stats(
    db: Session, codigo: str, desde: date | None = None, hasta: date | None = None
) -> IndicatorStatsResponse:
    validate_date_range(desde, hasta)
    indicator = get_indicator_by_code(db, codigo)

    filters = [IndicatorValue.indicador_id == indicator.id]
    if desde:
        filters.append(IndicatorValue.fecha >= desde)
    if hasta:
        filters.append(IndicatorValue.fecha <= hasta)

    agg_stmt = select(
        func.avg(IndicatorValue.valor),
        func.min(IndicatorValue.valor),
        func.max(IndicatorValue.valor),
        func.min(IndicatorValue.fecha),
        func.max(IndicatorValue.fecha),
    ).where(*filters)

    avg_val, min_val, max_val, min_date, max_date = db.execute(agg_stmt).one()

    if avg_val is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existen registros para '{codigo}' en el rango especificado.",
        )

    first_val = db.scalar(
        select(IndicatorValue.valor).where(
            IndicatorValue.indicador_id == indicator.id,
            IndicatorValue.fecha == min_date,
        )
    )
    last_val = db.scalar(
        select(IndicatorValue.valor).where(
            IndicatorValue.indicador_id == indicator.id,
            IndicatorValue.fecha == max_date,
        )
    )

    variacion_pct = 0.0
    if first_val and last_val and float(first_val) != 0:
        variacion_pct = round(
            ((float(last_val) - float(first_val)) / float(first_val)) * 100, 2
        )

    return IndicatorStatsResponse(
        codigo=indicator.codigo,
        desde=desde or min_date,
        hasta=hasta or max_date,
        promedio=round(float(avg_val), 2),
        minimo=round(float(min_val), 2),
        maximo=round(float(max_val), 2),
        variacion_pct=variacion_pct,
    )
