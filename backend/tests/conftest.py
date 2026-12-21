"""Fixtures compartidas de los tests."""

from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import asynccontextmanager

import httpx2
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.core.database import get_session
from app.main import create_app
from app.modules.auth import service as auth_service
from app.modules.ia.dependencies import get_ia_client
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


@pytest.fixture(autouse=True)
def jwt_de_prueba(monkeypatch: pytest.MonkeyPatch) -> None:
    """Firma los tokens con una clave fija, sin depender del .env de cada máquina."""
    monkeypatch.setattr(auth_service, "SECRET_KEY", "clave-de-prueba-con-mas-de-32-bytes")


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Cliente HTTP de la app para tests de endpoints.

    Cada test usa su propia base SQLite en memoria, vacía, en lugar de compalab.db.
    """
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)

    def session_de_prueba() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_session] = session_de_prueba
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def ia_handler(client: TestClient) -> Callable[..., list[httpx2.Request]]:
    """Reemplaza el core de IA de la app por un transporte simulado.

    Devuelve una función que instala el handler del test y retorna la lista de
    requests que reciba el cliente de IA.
    """

    def install(
        handler: Callable[[httpx2.Request], httpx2.Response],
        fake_responses: bool = False,
        max_context_messages: int = 10,
    ) -> list[httpx2.Request]:
        requests: list[httpx2.Request] = []

        def record(request: httpx2.Request) -> httpx2.Response:
            requests.append(request)
            return handler(request)

        async def override() -> AsyncIterator[IaClient]:
            http = httpx2.AsyncClient(transport=httpx2.MockTransport(record))
            ia = IaClient(
                "http://ia.local",
                max_context_messages=max_context_messages,
                http_client=http,
                fake_responses=fake_responses,
            )
            try:
                yield ia
            finally:
                await ia.aclose()

        client.app.dependency_overrides[get_ia_client] = override
        return requests

    return install
