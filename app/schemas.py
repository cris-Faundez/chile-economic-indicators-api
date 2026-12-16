from datetime import date
from pydantic import BaseModel, ConfigDict


class IndicatorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo: str
    nombre: str
    unidad_medida: str


class IndicatorValueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    fecha: date
    valor: float


class IndicatorSeriesResponse(BaseModel):
    codigo: str
    nombre: str
    unidad_medida: str
    valores: list[IndicatorValueResponse]


class IndicatorStatsResponse(BaseModel):
    codigo: str
    desde: date | None
    hasta: date | None
    promedio: float
    minimo: float
    maximo: float
    variacion_pct: float
