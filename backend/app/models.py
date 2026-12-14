from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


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
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)

    responsable: Optional[Usuario] = Relationship()
    conversaciones: List["Conversacion"] = Relationship(back_populates="companero")


class ConversacionBase(SQLModel):
    titulo: str
    activa: bool = True


class Conversacion(ConversacionBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    companero_id: int = Field(foreign_key="companero.id")
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)

    usuario: Optional[Usuario] = Relationship(back_populates="conversaciones")
    companero: Optional[Companero] = Relationship(back_populates="companero")
    mensajes: List["Mensaje"] = Relationship(back_populates="conversacion")


class MensajeBase(SQLModel):
    rol: str
    contenido: str


class Mensaje(MensajeBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversacion_id: int = Field(foreign_key="conversacion.id")
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)

    conversacion: Optional[Conversacion] = Relationship(back_populates="mensajes")


class AuditoriaBase(SQLModel):
    accion: str
    detalle: str


class Auditoria(AuditoriaBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: Optional[int] = Field(default=None, foreign_key="usuario.id")
    companero_id: Optional[int] = Field(default=None, foreign_key="companero.id")
    fecha: datetime = Field(default_factory=datetime.utcnow)

    usuario: Optional[Usuario] = Relationship(back_populates="auditorias")


class UsuarioRead(UsuarioBase):
    id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}


class CompaneroRead(CompaneroBase):
    id: int
    responsable_id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}


class ConversacionRead(ConversacionBase):
    id: int
    usuario_id: int
    companero_id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}


class MensajeRead(MensajeBase):
    id: int
    conversacion_id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}


class AuditoriaRead(AuditoriaBase):
    id: int
    usuario_id: Optional[int]
    companero_id: Optional[int]
    fecha: datetime
    model_config = {"from_attributes": True}
