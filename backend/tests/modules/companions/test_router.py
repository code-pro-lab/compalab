"""Tests del CRUD de compañeros (basados en test_auth_companeros.py del #33)."""

from fastapi.testclient import TestClient

DATOS_COMPANERO = {
    "nombre": "Test",
    "cargo": "Test",
    "edad": 30,
    "caracter": "test",
    "tono": "test",
    "reglas": ["Respondé en español", "Saludá antes de responder"],
    "modelo": "test",
}


def token_de(client: TestClient, username: str, rol: str) -> dict[str, str]:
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


def test_admin_crea_companero(client: TestClient) -> None:
    """Un admin crea un compañero y queda como su responsable."""
    headers = token_de(client, "admin_rrhh", "admin")

    respuesta = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre"] == "Test"
    assert respuesta.json()["reglas"] == [
        "Respondé en español",
        "Saludá antes de responder",
    ]


def test_usuario_comun_no_puede_crear(client: TestClient) -> None:
    """Un usuario sin rol admin recibe 403."""
    headers = token_de(client, "ana", "usuario")

    respuesta = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    assert respuesta.status_code == 403


def test_sin_token_no_puede_listar(client: TestClient) -> None:
    """Listar compañeros pide estar autenticado."""
    assert client.get("/api/companeros/").status_code in (401, 403)


def test_no_se_repite_nombre_y_cargo(client: TestClient) -> None:
    """Un segundo compañero con el mismo nombre y cargo devuelve 409."""
    headers = token_de(client, "admin_rrhh", "admin")
    client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    respuesta = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    assert respuesta.status_code == 409


def test_desactivar_lo_saca_de_la_lista_de_activos(client: TestClient) -> None:
    """Un compañero desactivado no aparece al listar solo los activos."""
    headers = token_de(client, "admin_rrhh", "admin")
    creado = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)
    companero_id = creado.json()["id"]

    client.patch(f"/api/companeros/{companero_id}/desactivar", headers=headers)
    activos = client.get("/api/companeros/", headers=headers).json()

    assert companero_id not in [c["id"] for c in activos]


def test_editar_solo_las_reglas_no_pisa_los_demas_campos(client: TestClient) -> None:
    """Una edición parcial actualiza las reglas y conserva el resto del compañero."""
    headers = token_de(client, "admin_rrhh", "admin")
    creado = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers).json()

    respuesta = client.put(
        f"/api/companeros/{creado['id']}",
        params={"reglas": ["Sé breve"]},
        headers=headers,
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["reglas"] == ["Sé breve"]
    assert datos["nombre"] == "Test"
    assert datos["modelo"] == "test"
