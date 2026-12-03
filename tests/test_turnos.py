"""Pruebas de la API y del servicio de turnos."""

import pytest
from fastapi.testclient import TestClient

from app.aplicacion import crear_aplicacion
from app.historial import HistorialConversaciones
from app.llm import Decision, ErrorModelo
from app.repositorio import RepositorioTickets
from app.servicio import ServicioTurnos


class ModeloFalso:
    """Modelo de prueba que devuelve decisiones prefijadas."""

    def __init__(self, *decisiones: Decision) -> None:
        self._decisiones = iter(decisiones)

    def decidir(self, texto: str, historial: list[dict]) -> Decision:
        return next(self._decisiones)


class ModeloConFalla:
    """Modelo de prueba que siempre falla."""

    def decidir(self, texto: str, historial: list[dict]) -> Decision:
        raise ErrorModelo("No se pudo comunicar con el modelo local.")


@pytest.fixture
def repositorio(tmp_path) -> RepositorioTickets:
    return RepositorioTickets(str(tmp_path / "auditoria.db"))


@pytest.fixture
def historial() -> HistorialConversaciones:
    return HistorialConversaciones(max_mensajes=6)


def crear_cliente(
    repositorio: RepositorioTickets,
    historial: HistorialConversaciones,
    modelo,
) -> TestClient:
    """Arma un cliente de pruebas con las dependencias indicadas."""
    servicio = ServicioTurnos(modelo, historial, repositorio)
    return TestClient(crear_aplicacion(servicio, repositorio))


def test_turno_sin_herramienta_acumula_historial(repositorio, historial):
    cliente = crear_cliente(
        repositorio,
        historial,
        ModeloFalso(Decision(respuesta="¿Qué número de PC es?")),
    )

    respuesta = cliente.post(
        "/turno", json={"id_usuario": "u1", "texto": "La PC no enciende"}
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "respuesta": "¿Qué número de PC es?",
        "herramienta": None,
        "ticket_id": None,
    }
    assert len(historial.obtener("u1")) == 2
    assert repositorio.listar_registros() == []


def test_turno_con_ticket_cierra_conversacion(repositorio, historial):
    cliente = crear_cliente(
        repositorio,
        historial,
        ModeloFalso(
            Decision(respuesta="Genero el ticket.", herramienta="crear_ticket")
        ),
    )

    respuesta = cliente.post(
        "/turno", json={"id_usuario": "u1", "texto": "Es la PC-12"}
    )

    assert respuesta.json()["ticket_id"] == "T-001"
    assert historial.obtener("u1") == []
    assert repositorio.listar_registros()[0]["ticket_id"] == "T-001"


def test_auditoria_devuelve_registros(repositorio, historial):
    repositorio.crear_ticket("u1")
    cliente = crear_cliente(repositorio, historial, ModeloFalso())

    respuesta = cliente.get("/auditoria")

    assert respuesta.json() == {
        "total": 1,
        "registros": [
            {
                "id": 1,
                "ticket_id": "T-001",
                "id_usuario": "u1",
                "evento": "Ticket creado",
            }
        ],
    }


def test_turno_invalido_devuelve_422(repositorio, historial):
    cliente = crear_cliente(repositorio, historial, ModeloFalso())

    respuesta = cliente.post("/turno", json={"id_usuario": "u1"})

    assert respuesta.status_code == 422


def test_error_del_modelo_devuelve_503(repositorio, historial):
    cliente = crear_cliente(repositorio, historial, ModeloConFalla())

    respuesta = cliente.post(
        "/turno", json={"id_usuario": "u1", "texto": "hola"}
    )

    assert respuesta.status_code == 503
