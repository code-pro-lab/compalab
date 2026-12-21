from typing import Optional

from sqlmodel import Session

from app.modules.audit.models import Auditoria


def registrar_auditoria(session: Session, accion: str, detalle: str, usuario_id: Optional[int] = None, companero_id: Optional[int] = None) -> Auditoria:
    entrada = Auditoria(usuario_id=usuario_id, companero_id=companero_id, accion=accion, detalle=detalle)
    session.add(entrada)
    session.commit()
    session.refresh(entrada)
    return entrada
