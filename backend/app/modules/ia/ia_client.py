"""Cliente HTTP contra el core de IA local (Ollama)."""

import asyncio
import json
from collections.abc import AsyncIterator

import httpx2

from app.modules.ia.schemas import CompanionConfig, Message

# Pausa entre palabras del streaming simulado para que el SSE se vea por partes.
FAKE_STREAM_DELAY_SECONDS = 0.01


class IaClientError(RuntimeError):
    """Error al comunicarse con el core de IA."""


class IaUnavailableError(IaClientError):
    """El core de IA no está disponible (conexión rechazada o error HTTP)."""


class IaTimeoutError(IaClientError):
    """El core de IA tardó demasiado en responder."""


class IaEmptyResponseError(IaClientError):
    """El core de IA terminó la respuesta sin devolver contenido."""


class IaClient:
    """Cliente sin estado de IA: cada llamada recibe su propia configuración."""

    def __init__(
        self,
        base_url: str,
        max_context_messages: int = 10,
        http_client: httpx2.AsyncClient | None = None,
        fake_responses: bool = False,
        timeout: float = 120.0,
    ) -> None:
        """Prepara el cliente contra `base_url`.

        `max_context_messages` acota los mensajes de historial enviados, `http_client`
        permite inyectar un transporte propio (por ejemplo en tests), `fake_responses`
        devuelve respuestas fijas mientras la IA no está lista y `timeout` es la espera
        máxima del cliente HTTP por defecto, en segundos.
        """
        self._base_url = base_url.rstrip("/")
        self._max_context_messages = max_context_messages
        self._http = http_client or httpx2.AsyncClient(timeout=timeout)
        self._fake_responses = fake_responses

    def _build_payload(
        self, config: CompanionConfig, messages: list[Message], *, stream: bool
    ) -> dict:
        """Arma el body de /api/chat, compartido por chat y chat_stream."""
        payload: dict = {
            "model": config.model,
            "messages": [
                {"role": "system", "content": config.system_prompt},
                *[
                    message.model_dump()
                    for message in messages[-self._max_context_messages :]
                ],
            ],
            "options": {
                "temperature": config.temperature,
                "num_predict": config.max_tokens,
            },
            "stream": stream,
        }
        if config.think is not None:
            payload["think"] = config.think
        return payload

    def _fake_answer(self, config: CompanionConfig) -> str:
        """Respuesta fija del modo de prueba, sin llamar al core."""
        nombre = config.companion_name or "el compañero"
        return f"Hola, soy {nombre}, esta es una respuesta de prueba"

    async def chat(self, config: CompanionConfig, messages: list[Message]) -> str:
        """Pide al modelo una respuesta usando la configuración de esta llamada."""
        if self._fake_responses:
            return self._fake_answer(config)

        payload = self._build_payload(config, messages, stream=False)
        response = await self._http.post(f"{self._base_url}/api/chat", json=payload)
        response.raise_for_status()
        try:
            content = response.json()["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise IaClientError(
                "el core de IA devolvió una respuesta inválida"
            ) from exc
        if not content:
            raise IaEmptyResponseError(
                "el core de IA devolvió una respuesta sin contenido"
            )
        return content

    async def chat_stream(
        self, config: CompanionConfig, messages: list[Message]
    ) -> AsyncIterator[str]:
        """Emite la respuesta del modelo por partes, a medida que llega.

        En modo de prueba parte la respuesta fija en palabras con una pausa breve.
        Contra el core real lee el NDJSON de Ollama y emite cada fragmento de
        contenido, cortando cuando el core marca `done`.
        """
        if self._fake_responses:
            words = self._fake_answer(config).split(" ")
            for index, word in enumerate(words):
                await asyncio.sleep(FAKE_STREAM_DELAY_SECONDS)
                yield word if index == len(words) - 1 else f"{word} "
            return

        payload = self._build_payload(config, messages, stream=True)
        emitted = False
        try:
            async with self._http.stream(
                "POST", f"{self._base_url}/api/chat", json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise IaClientError(
                            "el core de IA devolvió una respuesta inválida"
                        ) from exc
                    if chunk.get("error"):
                        raise IaClientError(
                            "el core de IA devolvió una respuesta inválida"
                        )
                    content = (chunk.get("message") or {}).get("content")
                    if content:
                        emitted = True
                        yield content
                    if chunk.get("done"):
                        break
        except httpx2.TimeoutException as exc:
            raise IaTimeoutError("el core de IA tardó demasiado en responder") from exc
        except httpx2.HTTPError as exc:
            raise IaUnavailableError("el core de IA no está disponible") from exc
        if not emitted:
            raise IaEmptyResponseError(
                "el core de IA terminó la respuesta sin devolver contenido"
            )

    async def list_models(self) -> list[str]:
        """Lista los modelos disponibles en el core de IA."""
        if self._fake_responses:
            return []
        response = await self._http.get(f"{self._base_url}/api/tags")
        response.raise_for_status()
        try:
            return [model["name"] for model in response.json()["models"]]
        except (KeyError, TypeError) as exc:
            raise IaClientError(
                "el core de IA devolvió un listado de modelos inválido"
            ) from exc

    async def aclose(self) -> None:
        """Cierra el cliente HTTP asociado."""
        await self._http.aclose()
