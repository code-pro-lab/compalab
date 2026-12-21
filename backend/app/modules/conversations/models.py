from datetime import datetime, timezone
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel

from app.modules.auth.models import Usuario
from app.modules.companions.models import Companero


class ConversacionBase(SQLModel):
    titulo: str
    activa: bool = True


class Conversacion(ConversacionBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    companero_id: int = Field(foreign_key="companero.id")
    fecha_creacion: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    usuario: Optional[Usuario] = Relationship(back_populates="conversaciones")
    companero: Optional[Companero] = Relationship(back_populates="conversaciones")
    mensajes: List["Mensaje"] = Relationship(back_populates="conversacion")


class MensajeBase(SQLModel):
    rol: str
    contenido: str


class Mensaje(MensajeBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversacion_id: int = Field(foreign_key="conversacion.id")
    fecha_creacion: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    conversacion: Optional[Conversacion] = Relationship(back_populates="mensajes")
