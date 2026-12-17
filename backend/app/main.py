"""Punto de entrada del server FastAPI."""

from fastapi import FastAPI

from app.modules.health.router import router as health_router


def create_app() -> FastAPI:
    """Crea la aplicación y monta los routers de cada módulo bajo /api."""
    application = FastAPI(title="Compalab API", version="0.1.0")
    application.include_router(health_router, prefix="/api")
    return application


app = create_app()
