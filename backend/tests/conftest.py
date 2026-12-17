"""Fixtures compartidas de los tests."""

from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

import httpx2
import pytest

from app.modules.ia.ia_client import IaClient


@pytest.fixture
def ia_client() -> Callable[..., object]:
    """Devuelve una fábrica de clientes de IA con transporte simulado."""

    @asynccontextmanager
    async def build(
        handler: Callable[[httpx2.Request], httpx2.Response],
        fake_responses: bool = False,
        max_context_messages: int = 10,
    ) -> AsyncIterator[IaClient]:
        """Abre un cliente contra un transporte falso y lo cierra al salir."""
        async with httpx2.AsyncClient(transport=httpx2.MockTransport(handler)) as http:
            yield IaClient(
                "http://ia.local",
                max_context_messages=max_context_messages,
                http_client=http,
                fake_responses=fake_responses,
            )

    return build
