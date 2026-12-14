from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
from sqlmodel import Session

from app.database import get_session
from app.models import AuditoriaRead, Usuario
from app.crud import listar_auditoria
from app.routers.auth import obtener_usuario_actual, usuario_actual_admin

router = APIRouter(prefix="/auditoria", tags=["auditoria"])


@router.get("/", response_model=List[AuditoriaRead])
def ver_auditoria(
    usuario_id: Optional[int] = Query(None),
    companero_id: Optional[int] = Query(None),
    fecha_desde: Optional[str] = Query(None),
    fecha_hasta: Optional[str] = Query(None),
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual_admin),
):
    fd = datetime.fromisoformat(fecha_desde) if fecha_desde else None
    fh = datetime.fromisoformat(fecha_hasta) if fecha_hasta else None
    return listar_auditoria(
        session=session,
        usuario_id=usuario_id,
        companero_id=companero_id,
        fecha_desde=fd,
        fecha_hasta=fh,
    )
