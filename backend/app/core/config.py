"""Configuración del server leída desde el entorno."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Variables de entorno del server y del core de IA."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    ia_base_url: str = "http://localhost:11434"
    server_port: int = 8000
    jwt_secret: str = ""
    ia_default_model: str = "qwen3.5:4b"
    max_context_messages: int = 10
    ia_fake_responses: bool = False
    database_url: str = "sqlite:///./compalab.db"


@lru_cache
def get_settings() -> Settings:
    """Devuelve la configuración una sola vez por proceso."""
    return Settings()
