"""Configuración de la aplicación leída desde variables de entorno."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Configuracion:
    """Parámetros de ejecución del servicio."""

    url_ollama: str
    modelo_ollama: str
    max_mensajes_historial: int
    ruta_base_datos: str
    tiempo_espera_ollama: float


def obtener_configuracion() -> Configuracion:
    """Arma la configuración usando variables de entorno con valores por defecto."""
    return Configuracion(
        url_ollama=os.getenv(
            "COMPALAB_URL_OLLAMA", "http://localhost:11434/api/chat"
        ),
        modelo_ollama=os.getenv("COMPALAB_MODELO_OLLAMA", "qwen2.5:3b"),
        max_mensajes_historial=int(
            os.getenv("COMPALAB_MAX_MENSAJES_HISTORIAL", "6")
        ),
        ruta_base_datos=os.getenv("COMPALAB_RUTA_BASE_DATOS", "auditoria.db"),
        tiempo_espera_ollama=float(
            os.getenv("COMPALAB_TIEMPO_ESPERA_OLLAMA", "30")
        ),
    )
