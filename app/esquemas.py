"""Esquemas de entrada y salida de la API."""

from pydantic import BaseModel, Field


class SolicitudTurno(BaseModel):
    """Mensaje que envía un usuario para ser atendido por el compañero virtual."""

    id_usuario: str = Field(
        ...,
        min_length=1,
        description="Identificador del usuario que inicia el turno.",
        examples=["usuario-1"],
    )
    texto: str = Field(
        ...,
        min_length=1,
        description="Mensaje escrito por el usuario.",
        examples=["La PC del laboratorio no enciende"],
    )


class RespuestaTurno(BaseModel):
    """Resultado del turno procesado."""

    respuesta: str = Field(
        ...,
        description="Respuesta del compañero virtual.",
    )
    herramienta: str | None = Field(
        default=None,
        description="Herramienta ejecutada durante el turno, si corresponde.",
        examples=["crear_ticket"],
    )
    ticket_id: str | None = Field(
        default=None,
        description="Identificador del ticket creado, si corresponde.",
        examples=["T-001"],
    )


class RegistroAuditoria(BaseModel):
    """Registro de auditoría asociado a un ticket."""

    id: int = Field(..., description="Identificador interno del registro.")
    ticket_id: str | None = Field(
        default=None, description="Identificador del ticket."
    )
    id_usuario: str | None = Field(
        default=None, description="Usuario que originó el registro."
    )
    evento: str | None = Field(
        default=None, description="Descripción del evento registrado."
    )


class RespuestaAuditoria(BaseModel):
    """Listado de registros de auditoría."""

    total: int = Field(..., description="Cantidad de registros devueltos.")
    registros: list[RegistroAuditoria] = Field(
        ..., description="Registros ordenados del más reciente al más antiguo."
    )
