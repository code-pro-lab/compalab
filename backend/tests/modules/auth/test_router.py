"""Tests de registro y login del módulo auth."""

from fastapi.testclient import TestClient


def registrar(client: TestClient, username: str = "ana", rol: str = "usuario"):
    """Registra un usuario con los datos mínimos que pide el endpoint."""
    return client.post(
        "/api/auth/registro",
        params={
            "username": username,
            "email": f"{username}@compalab.test",
            "password": "Usuario1234!",
            "rol": rol,
        },
    )


def test_registro_crea_el_usuario(client: TestClient) -> None:
    """El registro devuelve 201 con los datos públicos, sin la contraseña."""
    respuesta = registrar(client)

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["username"] == "ana"
    assert datos["rol"] == "usuario"
    assert "password_hash" not in datos


def test_registro_rechaza_usuario_repetido(client: TestClient) -> None:
    """Un username que ya existe devuelve 400."""
    registrar(client)

    assert registrar(client).status_code == 400


def test_registro_publico_no_permite_crear_admin(client: TestClient) -> None:
    """El registro público siempre crea usuarios comunes, aunque pidan admin."""
    respuesta = registrar(client, rol="admin")

    assert respuesta.status_code == 201
    assert respuesta.json()["rol"] == "usuario"


def test_login_devuelve_token(client: TestClient) -> None:
    """Con la contraseña correcta, el login devuelve un token bearer."""
    registrar(client)

    respuesta = client.post(
        "/api/auth/login", params={"username": "ana", "password": "Usuario1234!"}
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["token_type"] == "bearer"
    assert datos["access_token"]


def test_login_con_contrasena_incorrecta_devuelve_401(client: TestClient) -> None:
    """Una contraseña equivocada devuelve 401."""
    registrar(client)

    respuesta = client.post(
        "/api/auth/login", params={"username": "ana", "password": "otra"}
    )

    assert respuesta.status_code == 401
