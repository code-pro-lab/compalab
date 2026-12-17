"""Contratos del módulo de salud."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Estado del server y del core de IA."""

    status: Literal["ok"] = "ok"
    ia: Literal["ok", "error"]
