from datetime import UTC, datetime

from sqlmodel import Field, Relationship, SQLModel

from app.modules.auth.models import Usuario


class AuditoriaBase(SQLModel):
    accion: str
    detalle: str


class Auditoria(AuditoriaBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int | None = Field(default=None, foreign_key="usuario.id")
    companero_id: int | None = Field(default=None, foreign_key="companero.id")
    fecha: datetime = Field(default_factory=lambda: datetime.now(UTC))

    usuario: Usuario | None = Relationship(back_populates="auditorias")
