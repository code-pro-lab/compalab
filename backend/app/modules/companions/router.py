from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.core.database import get_session
from app.modules.audit.service import registrar_auditoria
from app.modules.auth.dependencies import obtener_usuario_actual, usuario_actual_admin
from app.modules.auth.models import Usuario
from app.modules.companions.models import Companero
from app.modules.companions.repository import (
    activar_desactivar_companero,
    crear_companero,
    editar_companero,
    listar_companeros,
    obtener_companero,
)
from app.modules.companions.schemas import CompaneroRead

router = APIRouter(prefix="/companeros", tags=["companeros"])


@router.post("/", response_model=CompaneroRead, status_code=status.HTTP_201_CREATED)
def crear_companero_endpoint(
    nombre: str,
    cargo: str,
    edad: int,
    caracter: str,
    tono: str,
    modelo: str,
    reglas: list[str] = Query(default_factory=list),
    avatar: Optional[str] = None,
    instrucciones_extra: Optional[str] = None,
    temperatura: float = 0.7,
    max_tokens: int = 4096,
    activo: bool = True,
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual_admin),
):
    existente = session.exec(
        select(Companero).where(
            Companero.nombre.ilike(nombre),
            Companero.cargo.ilike(cargo),
        )
    ).first()
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un compañero '{nombre}' con el cargo '{cargo}'. ID existente: {existente.id}",
        )

    # Validar que el responsable (admin autenticado) exista y tenga rol admin
    responsable = session.get(Usuario, admin.id)
    if not responsable or responsable.rol != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El responsable debe ser un usuario con rol admin",
        )

    from pydantic import BaseModel

    class DatosCompanero(BaseModel):
        nombre: str
        cargo: str
        edad: int
        avatar: Optional[str] = None
        caracter: str
        tono: str
        reglas: list[str]
        instrucciones_extra: Optional[str] = None
        modelo: str
        temperatura: float = 0.7
        max_tokens: int = 4096
        activo: bool = True

    datos = DatosCompanero(
        nombre=nombre, cargo=cargo, edad=edad, avatar=avatar, caracter=caracter,
        tono=tono, reglas=reglas, instrucciones_extra=instrucciones_extra,
        modelo=modelo, temperatura=temperatura, max_tokens=max_tokens, activo=activo,
    )
    companero = crear_companero(session, datos, responsable_id=admin.id)

    registrar_auditoria(
        session=session,
        accion="companero_creado",
        detalle=f"Compañero '{nombre}' creado por admin '{admin.username}'",
        usuario_id=admin.id,
        companero_id=companero.id,
    )
    return companero


@router.get("/", response_model=List[CompaneroRead])
def listar_companeros_endpoint(
    solo_activos: bool = True,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    return listar_companeros(session, solo_activos=solo_activos)


@router.get("/{companero_id}", response_model=CompaneroRead)
def ver_companero(
    companero_id: int,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    companero = obtener_companero(session, companero_id)
    if not companero:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compañero no encontrado")
    return companero


@router.put("/{companero_id}", response_model=CompaneroRead)
def editar_companero_endpoint(
    companero_id: int,
    nombre: Optional[str] = None,
    cargo: Optional[str] = None,
    edad: Optional[int] = None,
    avatar: Optional[str] = None,
    caracter: Optional[str] = None,
    tono: Optional[str] = None,
    reglas: Optional[list[str]] = Query(default=None),
    instrucciones_extra: Optional[str] = None,
    modelo: Optional[str] = None,
    temperatura: Optional[float] = None,
    max_tokens: Optional[int] = None,
    activo: Optional[bool] = None,
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual_admin),
):
    from pydantic import BaseModel

    class DatosEdicion(BaseModel):
        nombre: Optional[str] = None
        cargo: Optional[str] = None
        edad: Optional[int] = None
        avatar: Optional[str] = None
        caracter: Optional[str] = None
        tono: Optional[str] = None
        reglas: Optional[list[str]] = None
        instrucciones_extra: Optional[str] = None
        modelo: Optional[str] = None
        temperatura: Optional[float] = None
        max_tokens: Optional[int] = None
        activo: Optional[bool] = None

    cambios = {
        "nombre": nombre,
        "cargo": cargo,
        "edad": edad,
        "avatar": avatar,
        "caracter": caracter,
        "tono": tono,
        "reglas": reglas,
        "instrucciones_extra": instrucciones_extra,
        "modelo": modelo,
        "temperatura": temperatura,
        "max_tokens": max_tokens,
        "activo": activo,
    }
    datos = DatosEdicion(**{clave: valor for clave, valor in cambios.items() if valor is not None})

    if nombre is not None or cargo is not None:
        companero_actual = session.get(Companero, companero_id)
        if companero_actual:
            nuevo_nombre = nombre if nombre is not None else companero_actual.nombre
            nuevo_cargo = cargo if cargo is not None else companero_actual.cargo
            duplicado = session.exec(
                select(Companero).where(
                    Companero.id != companero_id,
                    Companero.nombre.ilike(nuevo_nombre),
                    Companero.cargo.ilike(nuevo_cargo),
                )
            ).first()
            if duplicado:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Ya existe otro compañero '{nuevo_nombre}' con el cargo '{nuevo_cargo}'. ID existente: {duplicado.id}",
                )

    companero = editar_companero(session, companero_id, datos)
    if not companero:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compañero no encontrado")

    registrar_auditoria(
        session=session,
        accion="companero_editado",
        detalle=f"Compañero ID {companero_id} editado por admin '{admin.username}'",
        usuario_id=admin.id,
        companero_id=companero_id,
    )
    return companero


@router.patch("/{companero_id}/activar", response_model=CompaneroRead)
def activar_companero(
    companero_id: int,
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual_admin),
):
    companero = activar_desactivar_companero(session, companero_id, True)
    if not companero:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compañero no encontrado")
    return companero


@router.patch("/{companero_id}/desactivar", response_model=CompaneroRead)
def desactivar_companero(
    companero_id: int,
    session: Session = Depends(get_session),
    admin: Usuario = Depends(usuario_actual_admin),
):
    companero = activar_desactivar_companero(session, companero_id, False)
    if not companero:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compañero no encontrado")
    return companero
