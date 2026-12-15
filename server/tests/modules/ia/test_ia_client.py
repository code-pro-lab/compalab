"""Tests del cliente de IA con respuestas simuladas."""

import json

import httpx2

from app.modules.ia.schemas import CompanionConfig, Message


def _config(**overrides: object) -> CompanionConfig:
    """Arma una configuración de compañero con valores por defecto."""
    base = {
        "model": "modelo",
        "temperature": 0.5,
        "max_tokens": 100,
        "system_prompt": "sos útil",
    }
    return CompanionConfig(**(base | overrides))


async def test_chat_usa_la_configuracion_de_cada_llamada(ia_client) -> None:
    """Dos llamadas con configuración distinta arman payloads y respuestas distintas."""
    payloads: list[dict] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        payload = json.loads(request.content)
        payloads.append(payload)
        return httpx2.Response(
            200,
            json={
                "message": {"content": f"respuesta-{payload['options']['temperature']}"}
            },
        )

    mensajes = [Message(role="user", content="hola")]
    async with ia_client(handler) as client:
        primera = await client.chat(
            _config(
                model="modelo-1", temperature=0.1, max_tokens=10, system_prompt="uno"
            ),
            mensajes,
        )
        segunda = await client.chat(
            _config(
                model="modelo-2", temperature=0.9, max_tokens=20, system_prompt="dos"
            ),
            mensajes,
        )

    assert primera == "respuesta-0.1"
    assert segunda == "respuesta-0.9"
    assert [payload["model"] for payload in payloads] == ["modelo-1", "modelo-2"]
    assert [payload["options"] for payload in payloads] == [
        {"temperature": 0.1, "num_predict": 10},
        {"temperature": 0.9, "num_predict": 20},
    ]
    assert [payload["messages"][0] for payload in payloads] == [
        {"role": "system", "content": "uno"},
        {"role": "system", "content": "dos"},
    ]
    assert all(payload["stream"] is False for payload in payloads)


async def test_list_models_devuelve_los_nombres(ia_client) -> None:
    """Devuelve los nombres de los modelos que expone el core."""
    rutas: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        rutas.append(request.url.path)
        modelos = {"models": [{"name": "qwen"}, {"name": "llama"}]}
        return httpx2.Response(200, json=modelos)

    async with ia_client(handler) as client:
        modelos = await client.list_models()

    assert modelos == ["qwen", "llama"]
    assert rutas == ["/api/tags"]


async def test_chat_en_modo_prueba_no_llama_al_core(ia_client) -> None:
    """En modo de prueba devuelve el texto fijo sin llamar al core."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise AssertionError("no debería llamar al core de IA")

    async with ia_client(handler, fake_responses=True) as client:
        respuesta = await client.chat(_config(companion_name="Ada"), [])

    assert respuesta == "Hola, soy Ada, esta es una respuesta de prueba"
