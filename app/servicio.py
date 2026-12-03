"""Orquestación de un turno de conversación."""

import json

from app.esquemas import RespuestaTurno
from app.historial import HistorialConversaciones
from app.llm import ModeloConversacional
from app.repositorio import RepositorioTickets

HERRAMIENTAS_PERMITIDAS = {"crear_ticket"}


class ServicioTurnos:
    """Combina historial, modelo y repositorio para resolver cada turno."""

    def __init__(
        self,
        modelo: ModeloConversacional,
        historial: HistorialConversaciones,
        repositorio: RepositorioTickets,
    ) -> None:
        self._modelo = modelo
        self._historial = historial
        self._repositorio = repositorio

    def procesar(self, id_usuario: str, texto: str) -> RespuestaTurno:
        """Pide una decisión al modelo y ejecuta la herramienta si corresponde."""
        decision = self._modelo.decidir(
            texto, self._historial.obtener(id_usuario)
        )

        self._historial.agregar(id_usuario, "user", texto)
        self._historial.agregar(
            id_usuario,
            "assistant",
            json.dumps(decision.model_dump(), ensure_ascii=False),
        )

        if decision.herramienta in HERRAMIENTAS_PERMITIDAS:
            ticket_id = self._repositorio.crear_ticket(id_usuario)
            self._historial.limpiar(id_usuario)
            return RespuestaTurno(
                respuesta=f"{decision.respuesta} (Ticket {ticket_id} creado)",
                herramienta="crear_ticket",
                ticket_id=ticket_id,
            )

        return RespuestaTurno(respuesta=decision.respuesta)
