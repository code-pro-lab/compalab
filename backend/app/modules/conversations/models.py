from datetime import UTC, datetime

from sqlmodel import Field, Relationship, SQLModel

from app.modules.auth.models import Usuario
from app.modules.companions.models import Companero


class ConversacionBase(SQLModel):
    titulo: str
    activa: bool = True


class Conversacion(ConversacionBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    companero_id: int = Field(foreign_key="companero.id")
    fecha_creacion: datetime = Field(default_factory=lambda: datetime.now(UTC))

    usuario: Usuario | None = Relationship(back_populates="conversaciones")
    companero: Companero | None = Relationship(back_populates="conversaciones")
    mensajes: list["Mensaje"] = Relationship(back_populates="conversacion")


class MensajeBase(SQLModel):
    rol: str
    contenido: str


class Mensaje(MensajeBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    conversacion_id: int = Field(foreign_key="conversacion.id")
    fecha_creacion: datetime = Field(default_factory=lambda: datetime.now(UTC))

    conversacion: Conversacion | None = Relationship(back_populates="mensajes")
