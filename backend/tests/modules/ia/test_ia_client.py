"""Tests del cliente de IA con respuestas simuladas."""

import json

import httpx2
import pytest

from app.modules.ia.ia_client import (
    IaClient,
    IaClientError,
    IaEmptyResponseError,
    IaTimeoutError,
    IaUnavailableError,
)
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


async def test_chat_acota_el_contexto_enviado(ia_client) -> None:
    """Envía sólo los últimos mensajes según max_context_messages."""
    payloads: list[dict] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        payloads.append(json.loads(request.content))
        return httpx2.Response(200, json={"message": {"content": "ok"}})

    mensajes = [Message(role="user", content=f"m{i}") for i in range(3)]
    async with ia_client(handler, max_context_messages=2) as client:
        await client.chat(_config(), mensajes)

    enviados = [mensaje["content"] for mensaje in payloads[0]["messages"][1:]]
    assert enviados == ["m1", "m2"]


async def test_chat_falla_con_respuesta_invalida(ia_client) -> None:
    """Lanza un error claro si el core no devuelve el contenido esperado."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json={"message": {}})

    async with ia_client(handler) as client:
        with pytest.raises(IaClientError):
            await client.chat(_config(), [])


async def test_chat_desactiva_el_razonamiento_si_se_pide(ia_client) -> None:
    """Envía think=false sólo cuando la configuración lo pide."""
    payloads: list[dict] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        payloads.append(json.loads(request.content))
        return httpx2.Response(200, json={"message": {"content": "ok"}})

    async with ia_client(handler) as client:
        await client.chat(_config(), [])
        await client.chat(_config(think=False), [])

    assert "think" not in payloads[0]
    assert payloads[1]["think"] is False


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


async def test_list_models_falla_con_listado_invalido(ia_client) -> None:
    """Lanza un error claro si el core devuelve modelos sin nombre."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json={"models": [{"sin": "nombre"}]})

    async with ia_client(handler) as client:
        with pytest.raises(IaClientError):
            await client.list_models()


async def test_list_models_en_modo_prueba_no_llama_al_core(ia_client) -> None:
    """En modo de prueba devuelve la lista vacía sin llamar al core."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise AssertionError("no debería llamar al core de IA")

    async with ia_client(handler, fake_responses=True) as client:
        modelos = await client.list_models()

    assert modelos == []


async def test_chat_en_modo_prueba_no_llama_al_core(ia_client) -> None:
    """En modo de prueba devuelve el texto fijo sin llamar al core."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise AssertionError("no debería llamar al core de IA")

    async with ia_client(handler, fake_responses=True) as client:
        respuesta = await client.chat(_config(companion_name="Ada"), [])

    assert respuesta == "Hola, soy Ada, esta es una respuesta de prueba"


async def test_aclose_cierra_el_cliente_http() -> None:
    """aclose cierra el cliente HTTP asociado."""
    transport = httpx2.MockTransport(lambda request: httpx2.Response(200))
    http = httpx2.AsyncClient(transport=transport)
    client = IaClient("http://ia.local", http_client=http)

    await client.aclose()

    assert http.is_closed


def _ndjson(*contents: str) -> httpx2.Response:
    """Arma una respuesta NDJSON como la del core en modo streaming."""
    lines = [
        json.dumps({"message": {"content": content}, "done": False})
        for content in contents
    ]
    lines.append(json.dumps({"message": {"content": ""}, "done": True}))
    return httpx2.Response(200, content=("\n".join(lines) + "\n").encode())


async def test_chat_stream_emite_los_tokens_del_core(ia_client) -> None:
    """Lee el NDJSON del core y emite cada fragmento de contenido."""
    payloads: list[dict] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        payloads.append(json.loads(request.content))
        return _ndjson("Hola", " mundo")

    mensajes = [Message(role="user", content="hola")]
    async with ia_client(handler) as client:
        tokens = [token async for token in client.chat_stream(_config(), mensajes)]

    assert tokens == ["Hola", " mundo"]
    assert payloads[0]["stream"] is True
    assert payloads[0]["messages"] == [
        {"role": "system", "content": "sos útil"},
        {"role": "user", "content": "hola"},
    ]


async def test_chat_stream_en_modo_prueba_emite_palabras(ia_client) -> None:
    """En modo de prueba parte la respuesta fija en palabras sin llamar al core."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise AssertionError("no debería llamar al core de IA")

    async with ia_client(handler, fake_responses=True) as client:
        tokens = [
            token
            async for token in client.chat_stream(_config(companion_name="Ada"), [])
        ]

    assert "".join(tokens) == "Hola, soy Ada, esta es una respuesta de prueba"
    assert len(tokens) > 1


async def test_chat_stream_falla_con_linea_invalida(ia_client) -> None:
    """Una línea que no es NDJSON válido corta el stream con un error claro."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, content=b"no-es-json\n")

    async with ia_client(handler) as client:
        with pytest.raises(IaClientError):
            async for _ in client.chat_stream(_config(), []):
                pass


async def test_chat_stream_falla_si_no_hay_contenido(ia_client) -> None:
    """Un stream sin contenido (sólo razonamiento) se reporta como respuesta vacía."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        lines = [
            json.dumps(
                {"message": {"content": "", "thinking": "pensando"}, "done": False}
            ),
            json.dumps({"message": {"content": ""}, "done": True}),
        ]
        return httpx2.Response(200, content=("\n".join(lines) + "\n").encode())

    async with ia_client(handler) as client:
        with pytest.raises(IaEmptyResponseError):
            async for _ in client.chat_stream(_config(), []):
                pass


async def test_chat_stream_tipifica_la_caida_del_core(ia_client) -> None:
    """Un error de conexión se reporta como IA no disponible."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("sin conexión")

    async with ia_client(handler) as client:
        with pytest.raises(IaUnavailableError):
            async for _ in client.chat_stream(_config(), []):
                pass


async def test_chat_stream_tipifica_el_timeout(ia_client) -> None:
    """Un timeout se reporta como IA que tardó demasiado."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ReadTimeout("lento")

    async with ia_client(handler) as client:
        with pytest.raises(IaTimeoutError):
            async for _ in client.chat_stream(_config(), []):
                pass
