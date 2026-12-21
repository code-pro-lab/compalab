from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel

from app.modules.auth.models import Usuario


class AuditoriaBase(SQLModel):
    accion: str
    detalle: str


class Auditoria(AuditoriaBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: Optional[int] = Field(default=None, foreign_key="usuario.id")
    companero_id: Optional[int] = Field(default=None, foreign_key="companero.id")
    fecha: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    usuario: Optional[Usuario] = Relationship(back_populates="auditorias")
