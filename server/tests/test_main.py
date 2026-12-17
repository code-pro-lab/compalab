"""Tests de la composición de la app: front estático y documentación."""

from fastapi.testclient import TestClient


def test_la_raiz_sirve_el_front(client: TestClient) -> None:
    """GET / devuelve el HTML placeholder del front."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Compalab" in response.text


def test_la_api_y_la_documentacion_siguen_disponibles(client: TestClient) -> None:
    """Montar el front en / no tapa /api, /docs ni /openapi.json."""
    assert client.get("/api/health").status_code == 200
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200
