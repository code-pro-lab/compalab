from datetime import datetime

from sqlmodel import Session, select

from app.modules.audit.models import Auditoria


def registrar_auditoria(
    session: Session,
    accion: str,
    detalle: str,
    usuario_id: int | None = None,
    companero_id: int | None = None,
) -> Auditoria:
    entrada = Auditoria(
        usuario_id=usuario_id,
        companero_id=companero_id,
        accion=accion,
        detalle=detalle,
    )
    session.add(entrada)
    session.commit()
    session.refresh(entrada)
    return entrada


def listar_auditoria(
    session: Session,
    usuario_id: int | None = None,
    companero_id: int | None = None,
    fecha_desde: datetime | None = None,
    fecha_hasta: datetime | None = None,
) -> list[Auditoria]:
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
