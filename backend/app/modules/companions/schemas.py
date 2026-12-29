"""Contratos del módulo de compañeros."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.modules.companions.models import CompaneroBase


class Companion(BaseModel):
    """Un compañero virtual: identidad, estilo y configuración de IA.

    Los campos de identidad y estilo son opcionales salvo el nombre y el cargo: el
    prompt omite los que están vacíos. La configuración de IA viaja en cada
    compañero y se mapea a `CompanionConfig` al llamar al core.
    """

    id: int
    nombre: str
    cargo: str
    edad: int | None = None
    caracter: str = ""
    tono: str = ""
    reglas: list[str] = Field(default_factory=list)
    instrucciones_extra: str = ""
    modelo: str
    temperatura: float = Field(ge=0.0, le=2.0)
    max_tokens: int = Field(gt=0)
    activo: bool = True


class CompaneroRead(CompaneroBase):
    id: int
    responsable_id: int
    fecha_creacion: datetime
    model_config = {"from_attributes": True}
