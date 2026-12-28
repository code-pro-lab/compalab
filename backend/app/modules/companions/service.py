"""Reglas de dominio de los compañeros."""

from sqlmodel import Session

from app.modules.companions import repository
from app.modules.companions.schemas import Companion


def get_companion(session: Session, companion_id: int) -> Companion | None:
    """Devuelve el compañero de la base como contrato del chat, o
    `None` si no existe."""
    companero = repository.obtener_companero(session, companion_id)
    if companero is None:
        return None
    return Companion(
        id=companero.id,
        nombre=companero.nombre,
        cargo=companero.cargo,
        edad=companero.edad,
        caracter=companero.caracter,
        tono=companero.tono,
        reglas=companero.reglas or [],
        instrucciones_extra=companero.instrucciones_extra or "",
        modelo=companero.modelo,
        temperatura=companero.temperatura,
        max_tokens=companero.max_tokens,
        activo=companero.activo,
    )
