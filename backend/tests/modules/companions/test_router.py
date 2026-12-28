"""Tests del CRUD de compañeros (basados en test_auth_companeros.py del #33)."""

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.modules.auth.models import Usuario
from app.modules.auth.service import hash_password

DATOS_COMPANERO = {
    "nombre": "Test",
    "cargo": "Test",
    "edad": 30,
    "caracter": "test",
    "tono": "test",
    "reglas": ["Respondé en español", "Saludá antes de responder"],
    "modelo": "test",
}


def crear_admin(session: Session, username: str = "admin_rrhh") -> Usuario:
    admin = Usuario(
        username=username,
        email=f"{username}@compalab.test",
        password_hash=hash_password("Clave1234!"),
        rol="admin",
    )
    session.add(admin)
    session.commit()
    session.refresh(admin)
    return admin


def token_de(
    client: TestClient, username: str, password: str = "Clave1234!"
) -> dict[str, str]:
    """Inicia sesión y devuelve el header con el token."""
    respuesta = client.post(
        "/api/auth/login", params={"username": username, "password": password}
    )
    assert respuesta.status_code == 200
    return {"Authorization": f"Bearer {respuesta.json()['access_token']}"}


def test_admin_crea_companero(client: TestClient, session: Session) -> None:
    """Un admin crea un compañero y queda como su responsable."""
    crear_admin(session)
    headers = token_de(client, "admin_rrhh")

    respuesta = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    assert respuesta.status_code == 201
    assert respuesta.json()["nombre"] == "Test"
    assert respuesta.json()["reglas"] == [
        "Respondé en español",
        "Saludá antes de responder",
    ]


def test_usuario_comun_no_puede_crear(client: TestClient) -> None:
    """Un usuario sin rol admin recibe 403."""
    client.post(
        "/api/auth/registro",
        params={
            "username": "ana",
            "email": "ana@compalab.test",
            "password": "Clave1234!",
        },
    )
    headers = token_de(client, "ana")

    respuesta = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    assert respuesta.status_code == 403


def test_sin_token_no_puede_listar(client: TestClient) -> None:
    """Listar compañeros pide estar autenticado."""
    assert client.get("/api/companeros/").status_code in (401, 403)


def test_no_se_repite_nombre_y_cargo(client: TestClient, session: Session) -> None:
    """Un segundo compañero con el mismo nombre y cargo devuelve 409."""
    crear_admin(session)
    headers = token_de(client, "admin_rrhh")
    client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    respuesta = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)

    assert respuesta.status_code == 409


def test_desactivar_lo_saca_de_la_lista_de_activos(
    client: TestClient, session: Session
) -> None:
    """Un compañero desactivado no aparece al listar solo los activos."""
    crear_admin(session)
    headers = token_de(client, "admin_rrhh")
    creado = client.post("/api/companeros/", params=DATOS_COMPANERO, headers=headers)
    companero_id = creado.json()["id"]

    client.patch(f"/api/companeros/{companero_id}/desactivar", headers=headers)
    activos = client.get("/api/companeros/", headers=headers).json()

    assert companero_id not in [c["id"] for c in activos]


def test_editar_solo_las_reglas_no_pisa_los_demas_campos(
    client: TestClient, session: Session
) -> None:
    """Una edición parcial actualiza las reglas y conserva el resto del compañero."""
    crear_admin(session)
    headers = token_de(client, "admin_rrhh")
    creado = client.post(
        "/api/companeros/", params=DATOS_COMPANERO, headers=headers
    ).json()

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
