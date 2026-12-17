"""Tests del endpoint de chat con SSE, memoria y errores."""

import json

import httpx2

from app.modules.conversations.schemas import ChatMessage


def _ndjson(*contents: str) -> httpx2.Response:
    """Arma una respuesta NDJSON como la del core en modo streaming."""
    lines = [
        json.dumps({"message": {"content": content}, "done": False})
        for content in contents
    ]
    lines.append(json.dumps({"message": {"content": ""}, "done": True}))
    return httpx2.Response(200, content=("\n".join(lines) + "\n").encode())


def _events(body: str) -> list[tuple[str, dict]]:
    """Parsea el cuerpo SSE en pares (evento, data)."""
    events: list[tuple[str, dict]] = []
    for block in body.strip().split("\n\n"):
        event_line, data_line = block.splitlines()
        events.append(
            (
                event_line.removeprefix("event: "),
                json.loads(data_line.removeprefix("data: ")),
            )
        )
    return events


def test_chat_streamea_por_partes(client, ia_handler) -> None:
    """Responde 200 text/event-stream con tokens incrementales y un evento done."""
    ia_handler(
        lambda request: httpx2.Response(500),
        fake_responses=True,
    )

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "no-cache"
    events = _events(response.text)
    assert events[-1] == ("done", {})
    tokens = [data["content"] for event, data in events[:-1] if event == "token"]
    assert len(tokens) > 1
    assert "".join(tokens) == "Hola, soy Lucía, esta es una respuesta de prueba"


def test_chat_desactiva_el_razonamiento(client, ia_handler) -> None:
    """El chat pide al core sin razonamiento para no gastar max_tokens pensando."""
    requests = ia_handler(lambda request: _ndjson("Hola"))

    client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert json.loads(requests[0].content)["think"] is False


def test_respuesta_sin_contenido_da_502_claro(client, ia_handler) -> None:
    """Si el modelo sólo razona y no responde, el 502 explica que no hubo contenido."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        lines = [
            json.dumps(
                {"message": {"content": "", "thinking": "pensando"}, "done": False}
            ),
            json.dumps({"message": {"content": ""}, "done": True}),
        ]
        return httpx2.Response(200, content=("\n".join(lines) + "\n").encode())

    ia_handler(handler)

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert response.status_code == 502
    assert response.json() == {"detail": "El core de IA no devolvió contenido"}


def test_los_tokens_sse_no_escapan_los_acentos(client, ia_handler) -> None:
    """El SSE viaja en UTF-8: los acentos se leen tal cual en curl o Swagger."""
    ia_handler(lambda request: _ndjson("¡Hola! ¿cómo estás?"))

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert "ó" in response.text
    assert "\\u00f3" not in response.text


def test_el_segundo_mensaje_ve_el_primero(client, ia_handler) -> None:
    """El historial guardado viaja como contexto en la siguiente llamada."""
    requests = ia_handler(lambda request: _ndjson("respuesta"))

    client.post("/api/chat", json={"conversation_id": 1, "message": "primero"})
    client.post("/api/chat", json={"conversation_id": 1, "message": "segundo"})

    enviado = json.loads(requests[1].content)
    assert [mensaje["content"] for mensaje in enviado["messages"][1:]] == [
        "primero",
        "respuesta",
        "segundo",
    ]


def test_el_contexto_se_acota_a_max_context_messages(client, ia_handler) -> None:
    """Sólo viajan los últimos N mensajes del historial."""
    requests = ia_handler(lambda request: _ndjson("ok"), max_context_messages=2)

    for texto in ["uno", "dos", "tres"]:
        client.post("/api/chat", json={"conversation_id": 1, "message": texto})

    enviado = json.loads(requests[2].content)
    assert [mensaje["content"] for mensaje in enviado["messages"][1:]] == [
        "ok",
        "tres",
    ]


def test_mensaje_vacio_da_400(client, ia_handler) -> None:
    """Un mensaje en blanco se rechaza antes de llamar a la IA."""
    requests = ia_handler(lambda request: _ndjson("no debería llegar"))

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "   "})

    assert response.status_code == 400
    assert response.json() == {"detail": "El mensaje no puede estar vacío"}
    assert requests == []


def test_conversacion_inexistente_da_404(client, ia_handler) -> None:
    """Un id de conversación desconocido responde 404 con el id."""
    ia_handler(lambda request: _ndjson("no debería llegar"))

    response = client.post("/api/chat", json={"conversation_id": 99, "message": "Hola"})

    assert response.status_code == 404
    assert response.json() == {"detail": "No existe la conversación 99"}


def test_companero_inactivo_da_409(client, ia_handler) -> None:
    """Una conversación con compañero inactivo responde 409 con el nombre."""
    ia_handler(lambda request: _ndjson("no debería llegar"))

    response = client.post("/api/chat", json={"conversation_id": 3, "message": "Hola"})

    assert response.status_code == 409
    assert response.json() == {"detail": "El compañero Nina está inactivo"}


def test_ia_caida_da_503(client, ia_handler) -> None:
    """Si el core rechaza la conexión responde 503 y no guarda el historial."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("sin conexión")

    ia_handler(handler)

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert response.status_code == 503
    assert response.json() == {"detail": "El core de IA no está disponible"}
    assert client.app.state.conversations.get_messages(1) == []


def test_timeout_de_ia_da_504(client, ia_handler) -> None:
    """Si el core no responde a tiempo responde 504."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ReadTimeout("lento")

    ia_handler(handler)

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert response.status_code == 504
    assert response.json() == {"detail": "El core de IA tardó demasiado en responder"}


def test_error_a_mitad_del_stream_no_guarda_el_historial(client, ia_handler) -> None:
    """Si el stream se corta, emite un evento error y deja el historial intacto."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        lines = [
            json.dumps({"message": {"content": "Hola"}, "done": False}),
            "{roto",
        ]
        return httpx2.Response(200, content=("\n".join(lines) + "\n").encode())

    ia_handler(handler)

    response = client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert response.status_code == 200
    events = _events(response.text)
    assert events[0] == ("token", {"content": "Hola"})
    assert events[-1] == (
        "error",
        {"detail": "El core de IA se cortó durante la respuesta"},
    )
    assert client.app.state.conversations.get_messages(1) == []


def test_el_historial_se_guarda_al_terminar(client, ia_handler) -> None:
    """Un stream exitoso guarda el turno completo en la conversación."""
    ia_handler(lambda request: _ndjson("Hola", " de nuevo"))

    client.post("/api/chat", json={"conversation_id": 1, "message": "Hola"})

    assert client.app.state.conversations.get_messages(1) == [
        ChatMessage(role="user", content="Hola"),
        ChatMessage(role="assistant", content="Hola de nuevo"),
    ]
