from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from sqlmodel import Session

from app.database import get_session
from app.models import Conversacion, Mensaje, Usuario, Companero
from app.crud import (
    crear_conversacion,
    listar_conversaciones_usuario,
    obtener_conversacion,
    renombrar_conversacion,
    borrar_conversacion,
    crear_mensaje,
    listar_mensajes_conversacion,
    registrar_auditoria,
    obtener_companero,
)
from app.routers.auth import obtener_usuario_actual, usuario_actual_admin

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


@router.get("/", response_model=List[dict])
def listar_mis_conversaciones(
    companero_id: Optional[int] = None,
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversación no encontrada")
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No podés ver conversaciones de otro usuario")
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversación no encontrada")
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No podés renombrar conversaciones de otro usuario")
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversación no encontrada")
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No podés borrar conversaciones de otro usuario")
    borrar_conversacion(session, conversacion_id)
    registrar_auditoria(
        session=session,
        accion="conversacion_borrada",
        detalle=f"Conversación ID {conversacion_id} borrada",
        usuario_id=usuario.id,
        companero_id=conversacion.companero_id,
    )
    return {"ok": True}

@router.post("/{conversacion_id}/mensajes")
def enviar_mensaje(
    conversacion_id: int,
    contenido: str,
    session: Session = Depends(get_session),
    usuario: Usuario = Depends(obtener_usuario_actual),
):
    conversacion = obtener_conversacion(session, conversacion_id)
    if not conversacion:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversación no encontrada")
    if conversacion.usuario_id != usuario.id and usuario.rol != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No podés escribir en conversaciones de otro usuario")

    crear_mensaje(
        session=session,
        conversacion_id=conversacion_id,
        rol="usuario",
        contenido=contenido,
    )

    companero = obtener_companero(session, conversacion.companero_id)
    from app.prompt_builder import build_system_prompt
    system_prompt = build_system_prompt(companero)

    respuesta = generar_respuesta_simulada(companero, contenido, system_prompt)

    crear_mensaje(
        session=session,
        conversacion_id=conversacion_id,
        rol="companero",
        contenido=respuesta,
    )

    registrar_auditoria(
        session=session,
        accion="mensaje",
        detalle=f"Mensaje en conversación ID {conversacion_id} con compañero ID {conversacion.companero_id}",
        usuario_id=usuario.id,
        companero_id=conversacion.companero_id,
    )

    return {
        "usuario": contenido,
        "companero": respuesta,
        "system_prompt_usado": system_prompt,
    }


def generar_respuesta_simulada(companero, contenido_usuario: str, system_prompt: str) -> str:
    nombre = companero.nombre
    tono = companero.tono.lower()
    caracter = companero.caracter.lower()

    if "recepcionista" in (companero.cargo or "").lower() or "amable" in caracter:
        return (
            f"¡Hola! Soy {nombre}, tu recepcionista. ¡Qué gusto saludarte! "
            f"Estoy acá para ayudarte con lo que necesites de forma amable y cálida. "
            f"Dijiste: '{contenido_usuario}'. ¿En qué más puedo asistirte hoy?"
        )
    else:
        return (
            f"Soy {nombre}, asistente técnico. He recibido tu consulta: "
            f"'{contenido_usuario}'. La analizaré con rigor y te daré una respuesta "
            f"técnica precisa. ¿Tenés algún requisito específico?"
        )

