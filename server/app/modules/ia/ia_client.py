"""Cliente HTTP contra el core de IA local (Ollama)."""

import httpx2

from app.modules.ia.schemas import CompanionConfig, Message


class IaClientError(RuntimeError):
    """Error al comunicarse con el core de IA."""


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

    async def chat(self, config: CompanionConfig, messages: list[Message]) -> str:
        """Pide al modelo una respuesta usando la configuración de esta llamada."""
        if self._fake_responses:
            nombre = config.companion_name or "el compañero"
            return f"Hola, soy {nombre}, esta es una respuesta de prueba"

        payload = {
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
            "stream": False,
        }
        if config.think is not None:
            payload["think"] = config.think
        response = await self._http.post(f"{self._base_url}/api/chat", json=payload)
        response.raise_for_status()
        try:
            content = response.json()["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise IaClientError(
                "el core de IA devolvió una respuesta inválida"
            ) from exc
        if not content:
            raise IaClientError("el core de IA devolvió una respuesta sin contenido")
        return content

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
