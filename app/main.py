"""Punto de entrada de la API (como RedemprendedoraApplication.java)."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401  (registra las entidades antes de crear las tablas)
from app.config import settings
from app.database import Base, engine
from app.exceptions import registrar_manejadores
from app.routers import categorias, productos


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    # Crea las tablas que falten al arrancar (como ddl-auto=update en Spring)
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="El Ceibo API", version="0.1.0", lifespan=ciclo_de_vida)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

registrar_manejadores(app)
app.include_router(categorias.router)
app.include_router(productos.router)
