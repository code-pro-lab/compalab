"""Tests del repositorio en memoria de conversaciones e historial."""

from app.modules.conversations.repository import ConversationRepository
from app.modules.conversations.schemas import ChatMessage


def test_conversacion_desconocida_no_tiene_companero() -> None:
    """Un id que no fue sembrado devuelve None en vez de fallar."""
    repository = ConversationRepository()

    assert repository.get_companion_id(99) is None


def test_conversaciones_sembradas_mapean_a_su_companero() -> None:
    """Las conversaciones de ejemplo arrancan ligadas a un compañero."""
    repository = ConversationRepository()

    assert repository.get_companion_id(1) == 1
    assert repository.get_companion_id(2) == 2
    assert repository.get_companion_id(3) == 3


def test_historial_desconocido_arranca_vacio() -> None:
    """Una conversación sin turnos guardados no tiene mensajes."""
    repository = ConversationRepository()

    assert repository.get_messages(1) == []


def test_append_turn_acumula_el_historial() -> None:
    """Cada turno guarda el mensaje del usuario y el de la asistente, en orden."""
    repository = ConversationRepository()

    repository.append_turn(1, "Hola", "¡Hola! ¿Qué necesitás?")
    repository.append_turn(1, "¿Quién sos?", "Soy Lucía.")

    assert repository.get_messages(1) == [
        ChatMessage(role="user", content="Hola"),
        ChatMessage(role="assistant", content="¡Hola! ¿Qué necesitás?"),
        ChatMessage(role="user", content="¿Quién sos?"),
        ChatMessage(role="assistant", content="Soy Lucía."),
    ]


def test_historiales_no_se_mezclan_entre_conversaciones() -> None:
    """Lo guardado en una conversación no aparece en otra."""
    repository = ConversationRepository()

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
