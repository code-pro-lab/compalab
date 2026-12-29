"""Tests de la configuración del server."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_modelo_por_defecto_sin_entorno(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sin IA_DEFAULT_MODEL en el entorno se usa el modelo del .env.example."""
    monkeypatch.delenv("IA_DEFAULT_MODEL", raising=False)

    assert Settings(_env_file=None).ia_default_model == "qwen3.5:4b"


def test_base_de_datos_por_defecto_sin_entorno(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sin DATABASE_URL en el entorno se usa el archivo SQLite del .env.example."""
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert Settings(_env_file=None).database_url == "sqlite:///./compalab.db"


def test_jwt_secret_corto_se_rechaza() -> None:
    """Una clave menor a 32 bytes se rechaza antes de generar tokens."""
    with pytest.raises(ValidationError, match="32 bytes"):
        Settings(_env_file=None, jwt_secret="CAMBIAR_POR_CLAVE_GENERADA")


def test_jwt_secret_de_32_bytes_se_acepta() -> None:
    """Una clave de 32 bytes o más pasa la validación."""
    assert Settings(_env_file=None, jwt_secret="a" * 32).jwt_secret == "a" * 32
