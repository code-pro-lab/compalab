from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.core.database import get_session
from app.modules.auth.models import Usuario
from app.modules.auth.service import get_current_user, require_admin

security = HTTPBearer()


def obtener_usuario_actual(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session),
) -> Usuario:
    token = credentials.credentials
    usuario = get_current_user(token, session)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido o expirado"
        )
    return usuario


def usuario_actual_admin(usuario: Usuario = Depends(obtener_usuario_actual)) -> Usuario:
    return require_admin(usuario)
