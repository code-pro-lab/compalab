"""Punto de entrada del server FastAPI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import create_db_and_tables
from app.core.seed import sembrar_datos_iniciales
from app.modules.audit.router import router as audit_router
from app.modules.auth.router import router as auth_router
from app.modules.companions.router import router as companions_router
from app.modules.conversations.router import router as conversations_router
from app.modules.conversations.router_conversaciones import (
    router as conversaciones_router,
)
from app.modules.health.router import router as health_router
from app.modules.ia.router import router as ia_router


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Crea las tablas y siembra los datos iniciales al arrancar el server."""
    create_db_and_tables()
    sembrar_datos_iniciales()
    yield


def create_app() -> FastAPI:
    """Crea la aplicación y monta los routers de cada módulo bajo /api."""
    # La documentación vive bajo /api: el túnel de producción solo enruta ese prefijo.
    application = FastAPI(
        title="Compalab API",
        version="0.1.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url="/api/redoc",
        lifespan=lifespan,
    )
    application.include_router(health_router, prefix="/api")
    application.include_router(ia_router, prefix="/api")
    application.include_router(conversations_router, prefix="/api")
    application.include_router(auth_router, prefix="/api")
    application.include_router(companions_router, prefix="/api")
    application.include_router(conversaciones_router, prefix="/api")
    application.include_router(audit_router, prefix="/api")
    return application


app = create_app()
