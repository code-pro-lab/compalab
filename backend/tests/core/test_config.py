"""Tests de la configuración del server."""

import pytest

from app.core.config import Settings


def test_modelo_por_defecto_sin_entorno(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sin IA_DEFAULT_MODEL en el entorno se usa el modelo del .env.example."""
    monkeypatch.delenv("IA_DEFAULT_MODEL", raising=False)

    assert Settings(_env_file=None).ia_default_model == "qwen3.5:4b"


def test_base_de_datos_por_defecto_sin_entorno(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sin DATABASE_URL en el entorno se usa el archivo SQLite del .env.example."""
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert Settings(_env_file=None).database_url == "sqlite:///./compalab.db"
