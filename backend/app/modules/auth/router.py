from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.core.database import create_db_and_tables, engine, get_session
from app.modules.audit.service import registrar_auditoria
from app.modules.auth.repository import crear_usuario, get_usuario_por_username
from app.modules.auth.schemas import UsuarioRead
from app.modules.auth.service import (
    authenticate_user,
    create_access_token,
    hash_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.on_event("startup")
def init_db():
    create_db_and_tables()


@router.post("/registro", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def registro(
    username: str,
    email: str,
    password: str,
    rol: str = "usuario",
    session: Session = Depends(get_session),
):
    if get_usuario_por_username(session, username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario ya existe")
    if rol not in ("usuario", "admin"):
        rol = "usuario"
    usuario = crear_usuario(
        session=session,
        username=username,
        email=email,
        password_hash=hash_password(password),
        rol=rol,
    )
    registrar_auditoria(
        session=session,
        accion="registro",
        detalle=f"Usuario '{username}' registrado con rol '{rol}'",
        usuario_id=usuario.id,
    )
    return usuario


@router.post("/login")
def login(
    username: str,
    password: str,
    session: Session = Depends(get_session),
):
    usuario = authenticate_user(session, username, password)
    if not usuario:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")
    token = create_access_token({"sub": usuario.username, "rol": usuario.rol})
    registrar_auditoria(
        session=session,
        accion="login",
        detalle=f"Usuario '{username}' inició sesión",
        usuario_id=usuario.id,
    )
    return {"access_token": token, "token_type": "bearer", "usuario": usuario.username, "rol": usuario.rol}
