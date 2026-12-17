"""Dependencias del módulo de IA."""

from collections.abc import AsyncIterator

from app.core.config import get_settings
from app.modules.ia.ia_client import IaClient


async def get_ia_client() -> AsyncIterator[IaClient]:
    """Crea un cliente de IA para el request y lo cierra al terminar."""
    settings = get_settings()
    client = IaClient(
        settings.ia_base_url,
        max_context_messages=settings.max_context_messages,
        fake_responses=settings.ia_fake_responses,
    )
    try:
        yield client
    finally:
        await client.aclose()
