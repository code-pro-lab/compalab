"""Conversaciones e historial en memoria hasta que exista la base de datos (#33)."""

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
