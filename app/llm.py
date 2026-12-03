"""Cliente del modelo local de Ollama y validación de su respuesta."""

from typing import Protocol

import httpx
from pydantic import BaseModel, Field

from app.config import Configuracion
from app.prompts import PROMPT_SISTEMA


class ErrorModelo(Exception):
    """Error al comunicarse con el modelo o al interpretar su respuesta."""


class Decision(BaseModel):
    """Decisión que devuelve el modelo para un turno."""

    respuesta: str = Field(
        ..., description="Texto que se muestra al usuario."
    )
    herramienta: str | None = Field(
        default=None, description="Herramienta que el modelo pide ejecutar."
    )


class ModeloConversacional(Protocol):
    """Contrato mínimo que debe cumplir un modelo para ser usado por el servicio."""

    def decidir(self, texto: str, historial: list[dict]) -> Decision:
        """Devuelve la decisión del modelo para el mensaje y el historial dados."""
        ...


class ClienteOllama:
    """Cliente HTTP del endpoint de chat de Ollama."""

    def __init__(self, configuracion: Configuracion) -> None:
        self._configuracion = configuracion

    def decidir(self, texto: str, historial: list[dict]) -> Decision:
        """Pide una decisión al modelo y valida que la respuesta sea un JSON esperado."""
        try:
            respuesta = httpx.post(
                self._configuracion.url_ollama,
                json={
                    "model": self._configuracion.modelo_ollama,
                    "stream": False,
                    "format": "json",
                    "options": {"temperature": 0},
                    "messages": [
                        {"role": "system", "content": PROMPT_SISTEMA},
                        *historial,
                        {"role": "user", "content": texto},
                    ],
                },
                timeout=self._configuracion.tiempo_espera_ollama,
            )
            respuesta.raise_for_status()
        except httpx.HTTPError as error:
            raise ErrorModelo(
                "No se pudo comunicar con el modelo local."
            ) from error

        try:
            contenido = respuesta.json()["message"]["content"]
            return Decision.model_validate_json(contenido)
        except (KeyError, TypeError, ValueError) as error:
            raise ErrorModelo(
                "El modelo devolvió una respuesta con un formato inválido."
            ) from error
