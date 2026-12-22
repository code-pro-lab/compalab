"""Tests de la consulta de auditoría con filtros (sólo admin)."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.modules.audit.models import Auditoria
from app.modules.auth.models import Usuario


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


def test_solo_admin_puede_consultar_la_auditoria(client: TestClient) -> None:
    """Un usuario común recibe 403 y sin token no se permite el acceso."""
    token_de(client, "admin_rrhh", "admin")
    headers_ana = token_de(client, "ana", "usuario")

    assert client.get("/api/auditoria").status_code in (401, 403)
    assert client.get("/api/auditoria", headers=headers_ana).status_code == 403


def test_admin_lista_los_eventos_registrados_por_los_endpoints(
    client: TestClient,
) -> None:
    """El registro y el login dejan eventos visibles para el admin."""
    headers_admin = token_de(client, "admin_rrhh", "admin")
    token_de(client, "ana", "usuario")

    respuesta = client.get("/api/auditoria", headers=headers_admin)

    assert respuesta.status_code == 200
    entradas = respuesta.json()
    assert [entrada["accion"] for entrada in entradas].count("login") == 2
    assert any(entrada["accion"] == "registro" for entrada in entradas)


def test_filtros_por_usuario_companero_y_fecha(
    client: TestClient, session: Session
) -> None:
    """Los filtros se combinan y las fechas sin zona se interpretan en UTC."""
    headers_admin = token_de(client, "admin_rrhh", "admin")
    token_de(client, "ana", "usuario")
    ana = session.exec(select(Usuario).where(Usuario.username == "ana")).first()
    admin = session.exec(
        select(Usuario).where(Usuario.username == "admin_rrhh")
    ).first()
    assert ana is not None and admin is not None

    temprano = datetime(2026, 12, 20, 10, tzinfo=UTC)
    tarde = temprano + timedelta(hours=4)
    session.add(
        Auditoria(
            usuario_id=ana.id,
            companero_id=7,
            accion="accion_vieja",
            detalle="vieja",
            fecha=temprano,
        )
    )
    session.add(
        Auditoria(
            usuario_id=ana.id,
            companero_id=7,
            accion="accion_nueva",
            detalle="nueva",
            fecha=tarde,
        )
    )
    session.commit()

    por_usuario = client.get(
        "/api/auditoria", params={"usuario_id": ana.id}, headers=headers_admin
    ).json()
    assert all(entrada["usuario_id"] == ana.id for entrada in por_usuario)
    assert {entrada["accion"] for entrada in por_usuario} >= {
        "registro",
        "login",
        "accion_vieja",
        "accion_nueva",
    }

    por_companero = client.get(
        "/api/auditoria", params={"companero_id": 7}, headers=headers_admin
    ).json()
    assert [entrada["accion"] for entrada in por_companero] == [
        "accion_nueva",
        "accion_vieja",
    ]
    assert all(entrada["usuario_id"] == ana.id for entrada in por_companero)

    por_fecha = client.get(
        "/api/auditoria",
        params={
            "usuario_id": ana.id,
            "companero_id": 7,
            "fecha_desde": "2026-12-20T11:00:00",
            "fecha_hasta": "2026-12-20T23:00:00",
        },
        headers=headers_admin,
    ).json()
    assert [entrada["accion"] for entrada in por_fecha] == ["accion_nueva"]

    sin_resultados = client.get(
        "/api/auditoria",
        params={"usuario_id": admin.id, "companero_id": 7},
        headers=headers_admin,
    ).json()
    assert sin_resultados == []


def test_fecha_invalida_devuelve_422(client: TestClient) -> None:
    """Una fecha que no se puede parsear se rechaza antes de consultar la base."""
    headers_admin = token_de(client, "admin_rrhh", "admin")

    respuesta = client.get(
        "/api/auditoria", params={"fecha_desde": "no-es-fecha"}, headers=headers_admin
    )

    assert respuesta.status_code == 422
