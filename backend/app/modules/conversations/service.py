"""Reglas de dominio del chat: compañero, prompt, IA e historial."""

from collections.abc import AsyncIterator
from dataclasses import dataclass

from app.modules.companions.prompt_builder import build_system_prompt
from app.modules.companions.service import get_companion
from app.modules.conversations.repository import ConversationRepository
from app.modules.ia.ia_client import IaClient, IaEmptyResponseError
from app.modules.ia.schemas import CompanionConfig, Message


class ChatError(Exception):
    """Error de dominio del chat; el router lo mapea a un status HTTP."""


class EmptyMessageError(ChatError):
    """El mensaje llegó vacío o sólo con espacios."""


class ConversationNotFoundError(ChatError):
    """No existe la conversación pedida."""

    def __init__(self, conversation_id: int) -> None:
        self.conversation_id = conversation_id
        super().__init__(f"No existe la conversación {conversation_id}")


class CompanionInactiveError(ChatError):
    """El compañero de la conversación está inactivo."""

    def __init__(self, nombre: str) -> None:
        self.nombre = nombre
        super().__init__(f"El compañero {nombre} está inactivo")


@dataclass
class ChatStream:
    """Respuesta en curso: primer token ya pedido y el resto del stream."""

    conversation_id: int
    user_message: str
    first_token: str
    rest: AsyncIterator[str]
    repository: ConversationRepository

    def save(self, assistant_text: str) -> None:
        """Guarda el turno completo cuando el stream terminó bien."""
        self.repository.append_turn(
            self.conversation_id, self.user_message, assistant_text
        )


async def start_chat(
    ia: IaClient,
    repository: ConversationRepository,
    conversation_id: int,
    message: str,
) -> ChatStream:
    """Valida el pedido y devuelve el stream con el primer token ya pedido.

    Pedir el primer token acá permite responder con el status HTTP correcto si la
    IA falla antes de abrir el stream; los errores posteriores se emiten como
    evento SSE. El turno se guarda recién cuando el stream termina bien.
    """
    if not message.strip():
        raise EmptyMessageError("El mensaje no puede estar vacío")
    companion_id = repository.get_companion_id(conversation_id)
    if companion_id is None:
        raise ConversationNotFoundError(conversation_id)
    companion = get_companion(companion_id)
    if companion is None:
        raise ConversationNotFoundError(conversation_id)
    if not companion.activo:
        raise CompanionInactiveError(companion.nombre)

    history = [
        Message(role=mensaje.role, content=mensaje.content)
        for mensaje in repository.get_messages(conversation_id)
    ]
    history.append(Message(role="user", content=message))
    config = CompanionConfig(
        model=companion.modelo,
        temperature=companion.temperatura,
        max_tokens=companion.max_tokens,
        system_prompt=build_system_prompt(companion),
        companion_name=companion.nombre,
        # Los compañeros usan presupuestos cortos: sin razonamiento, el modelo
        # responde antes de agotar max_tokens pensando.
        think=False,
    )

    stream = ia.chat_stream(config, history)
    try:
        first_token = await anext(stream)
    except StopAsyncIteration as exc:
        await stream.aclose()
        raise IaEmptyResponseError(
            "el core de IA terminó la respuesta sin devolver contenido"
        ) from exc
    except BaseException:
        await stream.aclose()
        raise
    return ChatStream(
        conversation_id=conversation_id,
        user_message=message,
        first_token=first_token,
        rest=stream,
        repository=repository,
    )
