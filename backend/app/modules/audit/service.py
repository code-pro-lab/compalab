"""Punto de entrada del módulo audit para los demás módulos (decisión 0003)."""

from sqlmodel import Session

from app.modules.audit import repository
from app.modules.audit.models import Auditoria


def registrar_auditoria(
    session: Session,
    accion: str,
    detalle: str,
    usuario_id: int | None = None,
    companero_id: int | None = None,
) -> Auditoria:
    """Guarda un evento de auditoría."""
    return repository.registrar_auditoria(
        session=session,
        accion=accion,
        detalle=detalle,
        usuario_id=usuario_id,
        companero_id=companero_id,
    )
