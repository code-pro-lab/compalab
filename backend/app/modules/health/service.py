"""Chequeo de salud del core de IA."""

import asyncio

import httpx2

from app.modules.ia.ia_client import IaClient, IaClientError

HEALTH_TIMEOUT_SECONDS = 2.0


async def check_ia(ia: IaClient) -> bool:
    """Devuelve si el core de IA responde, acotado por un timeout corto."""
    try:
        async with asyncio.timeout(HEALTH_TIMEOUT_SECONDS):
            await ia.list_models()
    except (TimeoutError, httpx2.HTTPError, IaClientError):
        return False
    return True
