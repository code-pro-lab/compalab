"""Conversaciones e historial en memoria hasta que exista la base de datos (#33)."""

from typing import List, Optional

from sqlmodel import Session, select

from app.modules.conversations.models import Conversacion, Mensaje
from app.modules.conversations.schemas import ChatMessage

# Conversación → compañero, sembrada igual que `companions/data.py`.
_SEEDED_COMPANIONS: dict[int, int] = {1: 1, 2: 2, 3: 3}


class ConversationRepository:
    """Guarda el mapeo conversación→compañero y el historial de mensajes.

    El historial vive en memoria y se pierde al reiniciar. Se instancia una vez
    por app para que cada test arranque con un estado limpio.
    """

    def __init__(self) -> None:
        """Siembra las conversaciones de ejemplo y el historial vacío."""
        self._companions: dict[int, int] = dict(_SEEDED_COMPANIONS)
        self._messages: dict[int, list[ChatMessage]] = {}

    def get_companion_id(self, conversation_id: int) -> int | None:
        """Devuelve el compañero de la conversación, o `None` si no existe."""
        return self._companions.get(conversation_id)

    def get_messages(self, conversation_id: int) -> list[ChatMessage]:
        """Devuelve una copia del historial de la conversación."""
        return list(self._messages.get(conversation_id, []))

    def append_turn(
        self, conversation_id: int, user_content: str, assistant_content: str
    ) -> None:
        """Guarda el turno completo: el mensaje del usuario y la respuesta."""
        messages = self._messages.setdefault(conversation_id, [])
        messages.append(ChatMessage(role="user", content=user_content))
        messages.append(ChatMessage(role="assistant", content=assistant_content))


# Funciones del #33: conversaciones y mensajes en la base de datos.


def crear_conversacion(session: Session, usuario_id: int, companero_id: int, titulo: str) -> Conversacion:
    conversacion = Conversacion(usuario_id=usuario_id, companero_id=companero_id, titulo=titulo)
    session.add(conversacion)
    session.commit()
    session.refresh(conversacion)
    return conversacion


def listar_conversaciones_usuario(session: Session, usuario_id: int, companero_id: Optional[int] = None) -> List[Conversacion]:
    stmt = select(Conversacion).where(Conversacion.usuario_id == usuario_id)
    if companero_id is not None:
        stmt = stmt.where(Conversacion.companero_id == companero_id)
    return session.exec(stmt).all()


def obtener_conversacion(session: Session, conversacion_id: int) -> Optional[Conversacion]:
    return session.get(Conversacion, conversacion_id)


def renombrar_conversacion(session: Session, conversacion_id: int, nuevo_titulo: str) -> Optional[Conversacion]:
    conversacion = session.get(Conversacion, conversacion_id)
    if not conversacion:
        return None
    conversacion.titulo = nuevo_titulo
    session.add(conversacion)
    session.commit()
    session.refresh(conversacion)
    return conversacion


def borrar_conversacion(session: Session, conversacion_id: int) -> bool:
    conversacion = session.get(Conversacion, conversacion_id)
    if not conversacion:
        return False
    session.delete(conversacion)
    session.commit()
    return True


def listar_mensajes_conversacion(session: Session, conversacion_id: int) -> List[Mensaje]:
    stmt = select(Mensaje).where(Mensaje.conversacion_id == conversacion_id).order_by(Mensaje.fecha_creacion.asc())
    return session.exec(stmt).all()
