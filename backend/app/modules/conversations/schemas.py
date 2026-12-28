"""Contratos del módulo de conversaciones."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.conversations.models import ConversacionBase, MensajeBase

ChatRole = Literal["user", "assistant"]


class ChatMessage(BaseModel):
    """Un mensaje del historial de una conversación."""

    role: ChatRole
    content: str


class ChatRequest(BaseModel):
    """Pedido de chat: a qué conversación y qué mensaje manda el usuario."""

    conversation_id: int = Field(gt=0)
    message: str


class ConversacionRead(ConversacionBase):
    id: int
    usuario_id: int
    companero_id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}


class MensajeRead(MensajeBase):
    id: int
    conversacion_id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}
