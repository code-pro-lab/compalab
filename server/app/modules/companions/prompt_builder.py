"""Armado del system prompt a partir de los campos del compañero."""

from app.modules.companions.schemas import Companion


def build_system_prompt(companion: Companion) -> str:
    """Arma el system prompt mínimo del compañero, omitiendo los campos vacíos."""
    presentacion = f"Sos {companion.nombre}"
    if companion.cargo:
        presentacion += f", {companion.cargo.lower()}"
    if companion.edad is not None:
        presentacion += f" de {companion.edad} años"
    lineas = [presentacion + "."]

    if companion.caracter:
        lineas.append(f"Tu carácter es {companion.caracter}.")
    if companion.tono:
        lineas.append(f"Tu tono es {companion.tono}.")
    if companion.reglas:
        reglas = "\n".join(f"- {regla}" for regla in companion.reglas)
        lineas.append(f"Reglas:\n{reglas}")
    if companion.instrucciones_extra:
        lineas.append(companion.instrucciones_extra)

    return "\n".join(lineas)
