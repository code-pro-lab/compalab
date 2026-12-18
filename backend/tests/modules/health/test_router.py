"""Tests del endpoint de salud."""

import asyncio
from collections.abc import Callable

import httpx2
import pytest
from fastapi.testclient import TestClient

from app.modules.health import service as health_service
from app.modules.health.service import check_ia


def test_ia_ok_devuelve_200(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Con el core de IA respondiendo, informa server e IA en ok."""
    requests = ia_handler(lambda request: httpx2.Response(200, json={"models": []}))

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "ia": "ok"}
    assert [request.url.path for request in requests] == ["/api/tags"]


def test_ia_caida_devuelve_503(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Una conexión rechazada con el core se informa como 503."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("conexión rechazada")

    ia_handler(handler)

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"status": "ok", "ia": "error"}


def test_timeout_de_ia_devuelve_503(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Un timeout del core se informa como 503."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ReadTimeout("timeout")

    ia_handler(handler)

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"status": "ok", "ia": "error"}


def test_modo_prueba_informa_ia_ok(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """En modo de prueba no consulta el core e informa la IA en ok."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise AssertionError("no debería llamar al core de IA")

    ia_handler(handler, fake_responses=True)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "ia": "ok"}


def test_documenta_la_respuesta_503(client: TestClient) -> None:
    """La respuesta de error queda documentada en OpenAPI."""
    respuestas = client.get("/api/openapi.json").json()["paths"]["/api/health"]["get"][
        "responses"
    ]

    assert "503" in respuestas
    assert "200" in respuestas


async def test_check_ia_corta_con_el_timeout_corto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Si el core no responde a tiempo, el chequeo devuelve False."""
    monkeypatch.setattr(health_service, "HEALTH_TIMEOUT_SECONDS", 0.01)

    class IaLenta:
        async def list_models(self) -> list[str]:
            await asyncio.sleep(1)
            return []

    assert await check_ia(IaLenta()) is False
