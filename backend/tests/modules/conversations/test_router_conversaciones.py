"""Tests de las conversaciones guardadas (basados en test_aislamiento.py del #33)."""

from fastapi.testclient import TestClient


def token_de(client: TestClient, username: str, rol: str = "usuario") -> dict[str, str]:
    """Registra un usuario, inicia sesión y devuelve el header con su token."""
    client.post(
        "/api/auth/registro",
        params={
            "username": username,
            "email": f"{username}@compalab.test",
            "password": "Clave1234!",
            "rol": rol,
        },
    )
    respuesta = client.post(
        "/api/auth/login", params={"username": username, "password": "Clave1234!"}
    )
    return {"Authorization": f"Bearer {respuesta.json()['access_token']}"}


def crear_conversacion(client: TestClient, headers: dict[str, str], titulo: str) -> int:
    """Crea una conversación con el compañero 1 y devuelve su id."""
    respuesta = client.post(
        "/api/conversaciones/",
        params={"companero_id": 1, "titulo": titulo},
        headers=headers,
    )
    assert respuesta.status_code == 201
    return respuesta.json()["id"]


def test_usuario_no_ve_conversacion_de_otro(client: TestClient) -> None:
    """Ana no puede ver la conversación de Luis."""
    headers_ana = token_de(client, "ana")
    headers_luis = token_de(client, "luis")
    conversacion_luis = crear_conversacion(client, headers_luis, "Chat de Luis")

    respuesta = client.get(
        f"/api/conversaciones/{conversacion_luis}", headers=headers_ana
    )

    assert respuesta.status_code == 403


def test_listar_muestra_solo_las_propias(client: TestClient) -> None:
    """Cada usuario lista solo sus conversaciones."""
    headers_ana = token_de(client, "ana")
    headers_luis = token_de(client, "luis")
    crear_conversacion(client, headers_ana, "Chat de Ana")
    crear_conversacion(client, headers_luis, "Chat de Luis")

    titulos = [
        c["titulo"]
        for c in client.get("/api/conversaciones/", headers=headers_ana).json()
    ]

    assert titulos == ["Chat de Ana"]


def test_renombrar_y_borrar(client: TestClient) -> None:
    """El dueño puede renombrar y borrar su conversación."""
    headers = token_de(client, "ana")
    conversacion = crear_conversacion(client, headers, "Primero")

    client.patch(
        f"/api/conversaciones/{conversacion}/renombrar",
        params={"nuevo_titulo": "Segundo"},
        headers=headers,
    )
    vista = client.get(f"/api/conversaciones/{conversacion}", headers=headers)
    assert vista.json()["titulo"] == "Segundo"

    client.delete(f"/api/conversaciones/{conversacion}", headers=headers)
    respuesta = client.get(f"/api/conversaciones/{conversacion}", headers=headers)
    assert respuesta.status_code == 404
