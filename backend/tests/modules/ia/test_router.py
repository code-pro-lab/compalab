"""Tests del endpoint de modelos de la IA."""

from collections.abc import Callable

import httpx2
from fastapi.testclient import TestClient


def test_lista_los_modelos_del_core(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """GET /api/modelos devuelve los modelos que expone el core."""
    requests = ia_handler(
        lambda request: httpx2.Response(
            200, json={"models": [{"name": "qwen"}, {"name": "llama"}]}
        )
    )

    response = client.get("/api/modelos")

    assert response.status_code == 200
    assert response.json() == {"modelos": ["qwen", "llama"]}
    assert [request.url.path for request in requests] == ["/api/tags"]


def test_lista_vacia_es_valida(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Si el core no tiene modelos, responde 200 con la lista vacía."""
    ia_handler(lambda request: httpx2.Response(200, json={"models": []}))

    response = client.get("/api/modelos")

    assert response.status_code == 200
    assert response.json() == {"modelos": []}


def test_ia_caida_devuelve_503(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Una conexión rechazada con el core se informa como 503."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("conexión rechazada")

    ia_handler(handler)

    response = client.get("/api/modelos")

    assert response.status_code == 503
    assert response.json() == {"detail": "El core de IA no está disponible"}


def test_timeout_devuelve_504(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Un timeout del core se informa como 504."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ReadTimeout("timeout")

    ia_handler(handler)

    response = client.get("/api/modelos")

    assert response.status_code == 504
    assert response.json() == {"detail": "El core de IA tardó demasiado en responder"}


def test_respuesta_invalida_devuelve_502(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """Un listado con formato inesperado se informa como 502."""
    ia_handler(
        lambda request: httpx2.Response(200, json={"models": [{"sin": "nombre"}]})
    )

    response = client.get("/api/modelos")

    assert response.status_code == 502
    assert response.json() == {
        "detail": "El core de IA devolvió una respuesta inválida"
    }
