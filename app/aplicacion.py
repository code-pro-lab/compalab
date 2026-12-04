"""Definición de la aplicación FastAPI y sus rutas."""

from fastapi import FastAPI, HTTPException

from app.esquemas import (
    RegistroAuditoria,
    RespuestaAuditoria,
    RespuestaTurno,
    SolicitudTurno,
)
from app.llm import ErrorModelo
from app.repositorio import RepositorioTickets
from app.servicio import ServicioTurnos


def crear_aplicacion(
    servicio: ServicioTurnos, repositorio: RepositorioTickets
) -> FastAPI:
    """Arma la aplicación con las dependencias recibidas.

    Recibir las dependencias permite reemplazarlas en pruebas sin depender
    de la configuración del entorno.
    """
    aplicacion = FastAPI(
        title="Compalab",
        description=(
            "API de compañeros virtuales para soporte técnico y gestiones "
            "del laboratorio."
        ),
        version="0.1.0",
    )

    @aplicacion.post("/turno", response_model=RespuestaTurno)
    def manejar_turno(datos: SolicitudTurno) -> RespuestaTurno:
        """Procesa un mensaje del usuario y devuelve la respuesta del compañero."""
        try:
            return servicio.procesar(datos.id_usuario, datos.texto)
        except ErrorModelo as error:
            raise HTTPException(status_code=503, detail=str(error)) from error

    @aplicacion.get("/auditoria", response_model=RespuestaAuditoria)
    def obtener_auditoria() -> RespuestaAuditoria:
        """Devuelve los tickets registrados en la base de auditoría."""
        registros = [
            RegistroAuditoria.model_validate(registro)
            for registro in repositorio.listar_registros()
        ]
        return RespuestaAuditoria(total=len(registros), registros=registros)

    return aplicacion
