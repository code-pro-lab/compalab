"""Reglas de dominio de los compañeros."""

from app.modules.companions.data import COMPANIONS
from app.modules.companions.schemas import Companion


def get_companion(companion_id: int) -> Companion | None:
    """Devuelve el compañero con ese id, o `None` si no existe."""
    return COMPANIONS.get(companion_id)
