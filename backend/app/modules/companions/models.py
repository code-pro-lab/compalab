from datetime import datetime, timezone
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel

from app.modules.auth.models import Usuario


class CompaneroBase(SQLModel):
    nombre: str
    cargo: str
    edad: int
    avatar: Optional[str] = None
    caracter: str
    tono: str
    reglas: str
    instrucciones_extra: Optional[str] = None
    modelo: str
    temperatura: float = 0.7
    max_tokens: int = 4096
    activo: bool = True


class Companero(CompaneroBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    responsable_id: int = Field(foreign_key="usuario.id")
    fecha_creacion: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    responsable: Optional[Usuario] = Relationship()
    conversaciones: List["Conversacion"] = Relationship(back_populates="companero")
