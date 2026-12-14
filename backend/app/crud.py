from typing import Optional, List
from datetime import datetime
from sqlmodel import Session, select

from app.models import (
    Usuario, Companero, Conversacion, Mensaje, Auditoria,
    UsuarioRead, CompaneroRead, ConversacionRead, MensajeRead, AuditoriaRead,
)


def get_usuario_por_username(session: Session, username: str) -> Optional[Usuario]:
    return session.exec(select(Usuario).where(Usuario.username == username)).first()


def crear_usuario(session: Session, username: str, email: str, password_hash: str, rol: str = "usuario") -> Usuario:
    usuario = Usuario(username=username, email=email, password_hash=password_hash, rol=rol)
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario


def crear_companero(session: Session, datos, responsable_id: Optional[int] = None) -> Companero:
    data = datos.model_dump()
    if responsable_id is not None:
        data["responsable_id"] = responsable_id
    companero = Companero(**data)
    session.add(companero)
    session.commit()
    session.refresh(companero)
    return companero


def listar_companeros(session: Session, solo_activos: bool = False) -> List[Companero]:
    stmt = select(Companero)
    if solo_activos:
        stmt = stmt.where(Companero.activo == True)
    return session.exec(stmt).all()


def obtener_companero(session: Session, companero_id: int) -> Optional[Companero]:
    return session.get(Companero, companero_id)


def editar_companero(session: Session, companero_id: int, datos) -> Optional[Companero]:
    companero = session.get(Companero, companero_id)
    if not companero:
        return None
    data = datos.model_dump(exclude_unset=True)
    for clave, valor in data.items():
        setattr(companero, clave, valor)
    session.add(companero)
    session.commit()
    session.refresh(companero)
    return companero


def activar_desactivar_companero(session: Session, companero_id: int, activo: bool) -> Optional[Companero]:
    companero = session.get(Companero, companero_id)
    if not companero:
        return None
    companero.activo = activo
    session.add(companero)
    session.commit()
    session.refresh(companero)
    return companero


def crear_conversacion(session: Session, usuario_id: int, companero_id: int, titulo: str) -> Conversacion:
    conversacion = Conversacion(usuario_id=usuario_id, companero_id=companero_id, titulo=titulo)
    session.add(conversacion)
    session.commit()
    session.refresh(conversacion)
    return conversacion


def listar_conversaciones_usuario(session: Session, usuario_id: int, companero_id: Optional[int] = None) -> List[Conversacion]:
    stmt = select(Conversacion).where(Conversacion.usuario_id == usuario_id)
    if companero_id is not None:
        stmt = stmt.where(Conversacion.companero_id == companero_id)
    return session.exec(stmt).all()


def obtener_conversacion(session: Session, conversacion_id: int) -> Optional[Conversacion]:
    return session.get(Conversacion, conversacion_id)


def renombrar_conversacion(session: Session, conversacion_id: int, nuevo_titulo: str) -> Optional[Conversacion]:
    conversacion = session.get(Conversacion, conversacion_id)
    if not conversacion:
        return None
    conversacion.titulo = nuevo_titulo
    session.add(conversacion)
    session.commit()
    session.refresh(conversacion)
    return conversacion


def borrar_conversacion(session: Session, conversacion_id: int) -> bool:
    conversacion = session.get(Conversacion, conversacion_id)
    if not conversacion:
        return False
    session.delete(conversacion)
    session.commit()
    return True


def crear_mensaje(session: Session, conversacion_id: int, rol: str, contenido: str) -> Mensaje:
    mensaje = Mensaje(conversacion_id=conversacion_id, rol=rol, contenido=contenido)
    session.add(mensaje)
    session.commit()
    session.refresh(mensaje)
    return mensaje


def listar_mensajes_conversacion(session: Session, conversacion_id: int) -> List[Mensaje]:
    stmt = select(Mensaje).where(Mensaje.conversacion_id == conversacion_id).order_by(Mensaje.fecha_creacion.asc())
    return session.exec(stmt).all()


def registrar_auditoria(session: Session, accion: str, detalle: str, usuario_id: Optional[int] = None, companero_id: Optional[int] = None) -> Auditoria:
    entrada = Auditoria(usuario_id=usuario_id, companero_id=companero_id, accion=accion, detalle=detalle)
    session.add(entrada)
    session.commit()
    session.refresh(entrada)
    return entrada


def listar_auditoria(session: Session, usuario_id: Optional[int] = None, companero_id: Optional[int] = None, fecha_desde: Optional[datetime] = None, fecha_hasta: Optional[datetime] = None) -> List[Auditoria]:
    stmt = select(Auditoria)
    if usuario_id is not None:
        stmt = stmt.where(Auditoria.usuario_id == usuario_id)
    if companero_id is not None:
        stmt = stmt.where(Auditoria.companero_id == companero_id)
    if fecha_desde is not None:
        stmt = stmt.where(Auditoria.fecha >= fecha_desde)
    if fecha_hasta is not None:
        stmt = stmt.where(Auditoria.fecha <= fecha_hasta)
    stmt = stmt.order_by(Auditoria.fecha.desc())
    return session.exec(stmt).all()
