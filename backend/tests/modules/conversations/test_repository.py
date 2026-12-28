"""Tests del repositorio de conversaciones e historial sobre SQLite."""

from sqlmodel import Session

from app.modules.conversations.repository import (
    ConversationRepository,
    crear_conversacion,
)
from app.modules.conversations.schemas import ChatMessage


def _conversacion(session: Session, conversacion_id: int, companero_id: int) -> None:
    """Crea una conversación con el id pedido para el usuario sembrado 1."""
    crear_conversacion(
        session,
        usuario_id=1,
        companero_id=companero_id,
        titulo=f"Conversación {conversacion_id}",
    )


def test_conversacion_desconocida_no_tiene_companero(session: Session) -> None:
    """Un id que no existe devuelve None en vez de fallar."""
    repository = ConversationRepository(session)

    assert repository.get_companion_id(99) is None


def test_conversaciones_apuntan_a_su_companero(
    session: Session, datos_iniciales
) -> None:
    """Cada conversación devuelve el compañero con el que fue creada."""
    _conversacion(session, 1, 1)
    _conversacion(session, 2, 2)

    repository = ConversationRepository(session)
    assert repository.get_companion_id(1) == 1
    assert repository.get_companion_id(2) == 2


def test_historial_desconocido_arranca_vacio(session: Session, datos_iniciales) -> None:
    """Una conversación sin turnos guardados no tiene mensajes."""
    _conversacion(session, 1, 1)
    repository = ConversationRepository(session)

    assert repository.get_messages(1) == []


def test_append_turn_guarda_en_la_base(session: Session, datos_iniciales) -> None:
    """Cada turno persiste el mensaje del usuario y el de la asistente, en orden."""
    _conversacion(session, 1, 1)
    repository = ConversationRepository(session)

    repository.append_turn(1, "Hola", "¡Hola! ¿Qué necesitás?")
    repository.append_turn(1, "¿Quién sos?", "Soy Lucía.")

    assert repository.get_messages(1) == [
        ChatMessage(role="user", content="Hola"),
        ChatMessage(role="assistant", content="¡Hola! ¿Qué necesitás?"),
        ChatMessage(role="user", content="¿Quién sos?"),
        ChatMessage(role="assistant", content="Soy Lucía."),
    ]
    # Otra sesión sobre la misma base ve el historial: no está en memoria.
    with Session(session.get_bind()) as otra_sesion:
        otra = ConversationRepository(otra_sesion).get_messages(1)
        assert otra == repository.get_messages(1)


def test_historiales_no_se_mezclan_entre_conversaciones(
    session: Session, datos_iniciales
) -> None:
    """Lo guardado en una conversación no aparece en otra."""
    _conversacion(session, 1, 1)
    _conversacion(session, 2, 2)
    repository = ConversationRepository(session)

    repository.append_turn(1, "Hola", "Hola desde Lucía")
    repository.append_turn(2, "Hola", "Hola desde Tomás")

    assert repository.get_messages(1) == [
        ChatMessage(role="user", content="Hola"),
        ChatMessage(role="assistant", content="Hola desde Lucía"),
    ]
    assert repository.get_messages(2) == [
        ChatMessage(role="user", content="Hola"),
        ChatMessage(role="assistant", content="Hola desde Tomás"),
    ]
