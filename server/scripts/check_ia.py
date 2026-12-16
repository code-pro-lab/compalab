"""Prueba el core de IA desde la terminal con un prompt simple."""

import argparse
import asyncio

from app.core.config import get_settings
from app.modules.ia.ia_client import IaClient
from app.modules.ia.schemas import CompanionConfig, Message


async def main() -> None:
    """Envía el prompt al core de IA y muestra la respuesta."""
    parser = argparse.ArgumentParser(description="Prueba el core de IA local.")
    parser.add_argument(
        "prompt",
        nargs="?",
        default="Hola, ¿quién sos?",
        help="Prompt a enviar al modelo.",
    )
    args = parser.parse_args()

    settings = get_settings()
    client = IaClient(
        settings.ia_base_url,
        max_context_messages=settings.max_context_messages,
        fake_responses=settings.ia_fake_responses,
    )
    try:
        config = CompanionConfig(
            model=settings.ia_default_model,
            temperature=0.7,
            max_tokens=1024,
            think=False,
            system_prompt="Sos un compañero útil. Respondé en español, breve.",
            companion_name="prueba",
        )
        mensaje = Message(role="user", content=args.prompt)
        respuesta = await client.chat(config, [mensaje])
        print(respuesta)
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
