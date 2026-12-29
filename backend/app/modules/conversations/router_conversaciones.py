from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.core.database import get_session
from app.modules.audit.service import registrar_auditoria
from app.modules.auth.dependencies import obtener_usuario_actual
from app.modules.auth.models import Usuario
from app.modules.conversations.repository import (
    borrar_conversacion,
    crear_conversacion,
    listar_conversaciones_usuario,
    listar_mensajes_conversacion,
    obtener_conversacion,
    renombrar_conversacion,
)

router = APIRouter(prefix="/conversaciones", tags=["conversaciones"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def crear_conversacion_endpoint(
    companero_id: int,
    titulo: str = "Nueva conversación",
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    conversacion = crear_conversacion(
        session=session,
        usuario_id=usuario.id,
        companero_id=companero_id,
        titulo=titulo,
    )
    registrar_auditoria(
        session=session,
        accion="conversacion_creada",
        detalle=f"Conversación '{titulo}' creada con compañero ID {companero_id}",
        usuario_id=usuario.id,
        companero_id=companero_id,
    )
    return {"id": conversacion.id, "titulo": conversacion.titulo}


@router.get("/", response_model=list[dict])
def listar_mis_conversaciones(
    companero_id: int | None = None,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    conversaciones = listar_conversaciones_usuario(
        session, usuario_id=usuario.id, companero_id=companero_id
    )
    return [
        {
            "id": c.id,
            "titulo": c.titulo,
            "companero_id": c.companero_id,
            "activa": c.activa,
            "fecha_creacion": c.fecha_creacion,
        }
        for c in conversaciones
    ]


@router.get("/{conversacion_id}", response_model=dict)
def ver_conversacion(
    conversacion_id: int,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    conversacion = obtener_conversacion(session, conversacion_id)
    if not conversacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversación no encontrada"
        )
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No podés ver conversaciones de otro usuario",
        )
    mensajes = listar_mensajes_conversacion(session, conversacion_id)
    return {
        "id": conversacion.id,
        "titulo": conversacion.titulo,
        "companero_id": conversacion.companero_id,
        "activa": conversacion.activa,
        "mensajes": [
            {
                "id": m.id,
                "rol": m.rol,
                "contenido": m.contenido,
                "fecha_creacion": m.fecha_creacion,
            }
            for m in mensajes
        ],
    }


@router.patch("/{conversacion_id}/renombrar")
def renombrar(
    conversacion_id: int,
    nuevo_titulo: str,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    conversacion = obtener_conversacion(session, conversacion_id)
    if not conversacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversación no encontrada"
        )
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No podés renombrar conversaciones de otro usuario",
        )
    renombrar_conversacion(session, conversacion_id, nuevo_titulo)
    return {"ok": True, "titulo": nuevo_titulo}


@router.delete("/{conversacion_id}")
def borrar(
    conversacion_id: int,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    conversacion = obtener_conversacion(session, conversacion_id)
    if not conversacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversación no encontrada",
        )
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No podés borrar conversaciones de otro usuario",
        )
    companero_id = conversacion.companero_id
    borrar_conversacion(session, conversacion_id)
    registrar_auditoria(
        session=session,
        accion="conversacion_borrada",
        detalle=f"Conversación ID {conversacion_id} borrada",
        usuario_id=usuario.id,
        companero_id=companero_id,
    )
    return {"ok": True}
