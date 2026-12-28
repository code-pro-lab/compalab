"""Punto de entrada del módulo audit para los demás módulos (decisión 0003)."""

from datetime import UTC, datetime

from sqlmodel import Session

from app.modules.audit import repository
from app.modules.audit.models import Auditoria


def _en_utc(fecha: datetime | None) -> datetime | None:
    """Normaliza las fechas a UTC para compararlas con las guardadas en la base."""
    if fecha is None:
        return None
    if fecha.tzinfo is None:
        return fecha.replace(tzinfo=UTC)
    return fecha.astimezone(UTC)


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


def listar_auditoria(
    session: Session,
    usuario_id: int | None = None,
    companero_id: int | None = None,
    fecha_desde: datetime | None = None,
    fecha_hasta: datetime | None = None,
) -> list[Auditoria]:
    """Devuelve los eventos que coinciden con los filtros, más recientes primero."""
    return repository.listar_auditoria(
        session=session,
        usuario_id=usuario_id,
        companero_id=companero_id,
        fecha_desde=_en_utc(fecha_desde),
        fecha_hasta=_en_utc(fecha_hasta),
    )
