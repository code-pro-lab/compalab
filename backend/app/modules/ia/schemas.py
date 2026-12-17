"""Contratos del módulo de IA."""

from typing import Literal

from pydantic import BaseModel, Field

Role = Literal["system", "user", "assistant"]


class Message(BaseModel):
    """Un mensaje del historial de conversación."""

    role: Role
    content: str


class ModelsResponse(BaseModel):
    """Listado de modelos disponibles en el core de IA."""

    modelos: list[str]


class CompanionConfig(BaseModel):
    """Configuración de un compañero para una llamada puntual al core de IA.

    No hay valores globales de IA: modelo, temperatura, máximo de tokens y system prompt
    viajan en cada llamada. `companion_name` es opcional y sólo lo usa el modo de
    prueba; `think` desactiva el razonamiento del modelo cuando es `False`.
    """

    model: str
    temperature: float = Field(ge=0.0, le=2.0)
    max_tokens: int = Field(gt=0)
    system_prompt: str
    companion_name: str | None = None
    think: bool | None = None
