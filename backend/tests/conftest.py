"""Fixtures compartidas de los tests."""

from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import asynccontextmanager

import httpx2
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app import main as app_main
from app.core import database
from app.core.database import get_session
from app.core.seed import sembrar_datos_iniciales as sembrar_en_sesion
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
    monkeypatch.setattr(
        auth_service, "SECRET_KEY", "clave-de-prueba-con-mas-de-32-bytes"
    )


@pytest.fixture(autouse=True)
def base_de_prueba(monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    """Cada test corre contra su propia base SQLite en memoria, vacía.

    El lifespan crea las tablas en esa base y no siembra datos, para que cada test
    arranque limpio y nunca toque `compalab.db`.
    """
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(app_main, "sembrar_datos_iniciales", lambda: None)
    yield engine
    engine.dispose()


@pytest.fixture
def session(base_de_prueba: Engine) -> Iterator[Session]:
    """Sesión de SQLModel sobre la base del test."""
    with Session(base_de_prueba) as sesion:
        yield sesion


@pytest.fixture
def datos_iniciales(session: Session) -> None:
    """Siembra el admin, los usuarios y los compañeros en la base del test."""
    sembrar_en_sesion(session)


@pytest.fixture
def client(base_de_prueba: Engine) -> Iterator[TestClient]:
    """Cliente HTTP de la app para tests de endpoints."""

    def session_de_prueba() -> Iterator[Session]:
        with Session(base_de_prueba) as sesion:
            yield sesion

    app = app_main.create_app()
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
