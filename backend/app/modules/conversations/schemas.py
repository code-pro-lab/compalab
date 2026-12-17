"""Contratos del módulo de conversaciones."""

from typing import Literal

from pydantic import BaseModel, Field

ChatRole = Literal["user", "assistant"]


class ChatMessage(BaseModel):
    """Un mensaje del historial de una conversación."""

    role: ChatRole
    content: str


class ChatRequest(BaseModel):
    """Pedido de chat: a qué conversación y qué mensaje manda el usuario."""

    conversation_id: int = Field(gt=0)
    message: str
