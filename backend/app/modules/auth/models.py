from datetime import UTC, datetime

from sqlmodel import Field, Relationship, SQLModel


class UsuarioBase(SQLModel):
    username: str
    email: str
    rol: str = "usuario"
    activo: bool = True


class Usuario(UsuarioBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    password_hash: str
    fecha_creacion: datetime = Field(default_factory=lambda: datetime.now(UTC))

    conversaciones: list["Conversacion"] = Relationship(back_populates="usuario")
    auditorias: list["Auditoria"] = Relationship(back_populates="usuario")
