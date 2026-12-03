"""Historial breve de conversaciones por usuario, en memoria."""

from collections import defaultdict, deque
from typing import Literal

Rol = Literal["user", "assistant"]


class HistorialConversaciones:
    """Guarda los últimos mensajes de cada usuario.

    El límite se aplica por usuario: al superarlo se descartan los mensajes
    más antiguos. La instancia es inyectable para poder reemplazarla en pruebas.
    """

    def __init__(self, max_mensajes: int = 6) -> None:
        if max_mensajes <= 0:
            raise ValueError("El máximo de mensajes debe ser mayor que cero.")
        self._max_mensajes = max_mensajes
        self._historiales: dict[str, deque[dict]] = defaultdict(
            lambda: deque(maxlen=self._max_mensajes)
        )

    def obtener(self, id_usuario: str) -> list[dict]:
        """Devuelve los mensajes guardados del usuario en formato de chat."""
        mensajes = self._historiales.get(id_usuario)
        return list(mensajes) if mensajes else []

    def agregar(self, id_usuario: str, rol: Rol, contenido: str) -> None:
        """Agrega un mensaje y descarta los más antiguos si se superó el límite."""
        self._historiales[id_usuario].append(
            {"role": rol, "content": contenido}
        )

    def limpiar(self, id_usuario: str) -> None:
        """Elimina el historial del usuario, por ejemplo al cerrar un ticket."""
        self._historiales.pop(id_usuario, None)
