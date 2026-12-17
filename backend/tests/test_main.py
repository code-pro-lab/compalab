"""Tests de la composición de la app y su documentación."""

from collections.abc import Callable

import httpx2
from fastapi.testclient import TestClient


def test_la_api_y_la_documentacion_estan_disponibles(
    client: TestClient,
    ia_handler: Callable[..., list[httpx2.Request]],
) -> None:
    """La app expone /api, /docs y /openapi.json."""
    ia_handler(lambda request: httpx2.Response(200, json={"models": []}))

    assert client.get("/api/health").status_code == 200
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200
