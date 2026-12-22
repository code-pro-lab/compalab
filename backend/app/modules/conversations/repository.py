"""Persistencia de conversaciones e historial en SQLite."""

from sqlmodel import Session, select

from app.modules.conversations.models import Conversacion, Mensaje
from app.modules.conversations.schemas import ChatMessage


class ConversationRepository:
    """Acceso a la conversación y su historial para el chat, por request.

    Mantiene la interfaz del repositorio en memoria de #32 (`get_companion_id`,
    `get_messages`, `append_turn`) para que el service y el stream no cambien su flujo.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_conversation(self, conversation_id: int) -> Conversacion | None:
        """Devuelve la conversación de la base, o `None` si no existe."""
        return obtener_conversacion(self.session, conversation_id)

    def get_companion_id(self, conversation_id: int) -> int | None:
        """Devuelve el compañero de la conversación, o `None` si no existe."""
        conversacion = self.get_conversation(conversation_id)
        return conversacion.companero_id if conversacion is not None else None

    def get_messages(self, conversation_id: int) -> list[ChatMessage]:
        """Devuelve el historial guardado en la base como mensajes del chat."""
        return [
            ChatMessage(role=mensaje.rol, content=mensaje.contenido)
            for mensaje in listar_mensajes_conversacion(self.session, conversation_id)
        ]

    def append_turn(
        self, conversation_id: int, user_content: str, assistant_content: str
    ) -> None:
        """Guarda el turno completo: el mensaje del usuario y la respuesta."""
        crear_mensaje(self.session, conversation_id, "user", user_content)
        crear_mensaje(self.session, conversation_id, "assistant", assistant_content)


# Funciones del #33: conversaciones y mensajes en la base de datos.


def crear_conversacion(
    session: Session, usuario_id: int, companero_id: int, titulo: str
) -> Conversacion:
    conversacion = Conversacion(
        usuario_id=usuario_id, companero_id=companero_id, titulo=titulo
    )
    session.add(conversacion)
    session.commit()
    session.refresh(conversacion)
    return conversacion


def listar_conversaciones_usuario(
    session: Session, usuario_id: int, companero_id: int | None = None
) -> list[Conversacion]:
    stmt = select(Conversacion).where(Conversacion.usuario_id == usuario_id)
    if companero_id is not None:
        stmt = stmt.where(Conversacion.companero_id == companero_id)
    return session.exec(stmt).all()


def obtener_conversacion(session: Session, conversacion_id: int) -> Conversacion | None:
    return session.get(Conversacion, conversacion_id)


def renombrar_conversacion(
    session: Session, conversacion_id: int, nuevo_titulo: str
) -> Conversacion | None:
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
    mensajes = session.exec(
        select(Mensaje).where(Mensaje.conversacion_id == conversacion_id)
    ).all()
    for mensaje in mensajes:
        session.delete(mensaje)
    session.delete(conversacion)
    session.commit()
    return True


def crear_mensaje(
    session: Session, conversacion_id: int, rol: str, contenido: str
) -> Mensaje:
    mensaje = Mensaje(
        conversacion_id=conversacion_id, rol=rol, contenido=contenido
    )
    session.add(mensaje)
    session.commit()
    session.refresh(mensaje)
    return mensaje


def listar_mensajes_conversacion(
    session: Session, conversacion_id: int
) -> list[Mensaje]:
    stmt = (
        select(Mensaje)
        .where(Mensaje.conversacion_id == conversacion_id)
        .order_by(Mensaje.fecha_creacion.asc(), Mensaje.id.asc())
    )
    return session.exec(stmt).all()
