"""Punto de entrada del server FastAPI."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.modules.conversations.repository import ConversationRepository
from app.modules.conversations.router import router as conversations_router
from app.modules.health.router import router as health_router
from app.modules.ia.router import router as ia_router

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app() -> FastAPI:
    """Crea la aplicación y monta los routers de cada módulo bajo /api."""
    application = FastAPI(title="Compalab API", version="0.1.0")
    # Una instancia por app: el historial en memoria no se comparte entre tests.
    application.state.conversations = ConversationRepository()
    application.include_router(health_router, prefix="/api")
    application.include_router(ia_router, prefix="/api")
    application.include_router(conversations_router, prefix="/api")
    # El front va último: montado en /, taparía /api y /docs si fuera antes.
    application.mount(
        "/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend"
    )
    return application


app = create_app()
