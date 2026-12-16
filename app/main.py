from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import Base, engine
from app.routers import indicators


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Monitor de Indicadores Económicos de Chile",
    description="API REST para consulta y análisis estadístico de UF, Dólar y UTM.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(indicators.router)
