"""Consulta de auditoría: sólo para administradores."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.core.database import get_session
from app.modules.audit.schemas import AuditoriaRead
from app.modules.audit.service import listar_auditoria
from app.modules.auth.dependencies import usuario_actual_admin
from app.modules.auth.models import Usuario

router = APIRouter(prefix="/auditoria", tags=["auditoria"])


@router.get("/", response_model=list[AuditoriaRead])
def ver_auditoria(
    usuario_id: int | None = None,
    companero_id: int | None = None,
    fecha_desde: datetime | None = Query(default=None),
    fecha_hasta: datetime | None = Query(default=None),
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual_admin),
) -> list[AuditoriaRead]:
    """Lista los eventos de auditoría con filtros opcionales."""
    return listar_auditoria(
        session=session,
        usuario_id=usuario_id,
        companero_id=companero_id,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
    )
