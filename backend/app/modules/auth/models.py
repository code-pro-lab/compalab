from datetime import datetime
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class UsuarioBase(SQLModel):
    username: str
    email: str
    rol: str = "usuario"
    activo: bool = True


class Usuario(UsuarioBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)

    conversaciones: List["Conversacion"] = Relationship(back_populates="usuario")
    auditorias: List["Auditoria"] = Relationship(back_populates="usuario")