"""Tests del armado del system prompt de los compañeros."""

from app.modules.companions.prompt_builder import build_system_prompt
from app.modules.companions.schemas import Companion
from app.modules.companions.service import get_companion


def _companion(**overrides: object) -> Companion:
    """Arma un compañero con valores por defecto para probar el prompt."""
    base = {
        "id": 1,
        "nombre": "Lucía",
        "cargo": "Recepcionista",
        "edad": 28,
        "caracter": "cálida y curiosa",
        "tono": "cercano",
        "reglas": ["Respondé en español"],
        "instrucciones_extra": "",
        "modelo": "modelo",
        "temperatura": 0.7,
        "max_tokens": 100,
        "activo": True,
    }
    return Companion(**(base | overrides))


def test_incluye_identidad_y_personalidad() -> None:
    """El prompt presenta al compañero con su cargo, edad, carácter y tono."""
    prompt = build_system_prompt(_companion())

    assert "Sos Lucía, recepcionista de 28 años." in prompt
    assert "Tu carácter es cálida y curiosa." in prompt
    assert "Tu tono es cercano." in prompt
    assert "- Respondé en español" in prompt


def test_omite_los_campos_vacios() -> None:
    """Los campos sin valor no dejan frases vacías en el prompt."""
    prompt = build_system_prompt(
        _companion(
            edad=None,
            caracter="",
            tono="",
            reglas=[],
            instrucciones_extra="",
        )
    )

    assert prompt == "Sos Lucía, recepcionista."


def test_incluye_las_instrucciones_extra() -> None:
    """Las instrucciones extra se agregan cuando existen."""
    prompt = build_system_prompt(
        _companion(instrucciones_extra="Si no sabés algo, decilo.")
    )

    assert prompt.endswith("Si no sabés algo, decilo.")


def test_dos_companeros_dan_prompts_distintos(session, datos_iniciales) -> None:
    """Dos compañeros sembrados en la base arman prompts distintos."""
    lucia = get_companion(session, 1)
    tomas = get_companion(session, 2)

    assert lucia is not None
    assert tomas is not None
    assert build_system_prompt(lucia) != build_system_prompt(tomas)
    assert "- Respondé en español" in build_system_prompt(lucia)
