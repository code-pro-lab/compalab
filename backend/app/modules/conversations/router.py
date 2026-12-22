"""Endpoint de chat con streaming SSE."""

import json
from collections.abc import AsyncIterator
from typing import Annotated

import httpx2
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from app.core.database import get_session
from app.modules.auth.dependencies import obtener_usuario_actual
from app.modules.auth.models import Usuario
from app.modules.conversations.repository import ConversationRepository
from app.modules.conversations.schemas import ChatRequest
from app.modules.conversations.service import (
    ChatStream,
    CompanionInactiveError,
    ConversationForbiddenError,
    ConversationNotFoundError,
    EmptyMessageError,
    start_chat,
)
from app.modules.ia.dependencies import get_ia_client
from app.modules.ia.ia_client import (
    IaClient,
    IaClientError,
    IaEmptyResponseError,
    IaTimeoutError,
    IaUnavailableError,
)

router = APIRouter(prefix="/chat", tags=["chat"])

SSE_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
STREAM_ERROR_DETAIL = "El core de IA se cortó durante la respuesta"


def get_conversation_repository(
    session: Session = Depends(get_session),
) -> ConversationRepository:
    """Entrega el repositorio de conversaciones sobre la sesión de la request."""
    return ConversationRepository(session)


def _sse(event: str, data: dict) -> str:
    """Formatea un evento SSE (UTF-8 sin escapar acentos)."""
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


async def _events(stream: ChatStream) -> AsyncIterator[str]:
    """Emite los tokens como SSE y guarda el turno sólo si termina bien."""
    parts = [stream.first_token]
    yield _sse("token", {"content": stream.first_token})
    try:
        async for token in stream.rest:
            parts.append(token)
            yield _sse("token", {"content": token})
    except (IaClientError, httpx2.HTTPError):
        yield _sse("error", {"detail": STREAM_ERROR_DETAIL})
        return
    stream.save("".join(parts))
    yield _sse("done", {})


@router.post(
    "",
    summary="Conversa con un compañero",
    description=(
        "Responde por streaming (SSE): eventos `token` con cada fragmento, "
        "`done` al terminar o `error` si la IA se corta a mitad.\n\n"
        "```bash\n"
        "curl -N -X POST http://localhost:8000/api/chat \\\n"
        "  -H 'Content-Type: application/json' \\\n"
        "  -H 'Authorization: Bearer <token>' \\\n"
        '  -d \'{"conversation_id": 1, "message": "Hola, ¿quién sos?"}\'\n'
        "```"
    ),
    responses={
        200: {
            "description": "Stream SSE con eventos token/done/error",
            "content": {
                "text/event-stream": {
                    "example": (
                        'event: token\ndata: {"content": "Hola"}\n\n'
                        "event: done\ndata: {}\n\n"
                    )
                }
            },
        },
        400: {"description": "El mensaje no puede estar vacío"},
        401: {"description": "Falta un token válido"},
        403: {"description": "La conversación pertenece a otro usuario"},
        404: {"description": "No existe la conversación"},
        409: {"description": "El compañero está inactivo"},
        502: {"description": "El core de IA devolvió una respuesta inválida o vacía"},
        503: {"description": "El core de IA no está disponible"},
        504: {"description": "El core de IA tardó demasiado en responder"},
    },
)
async def chat(
    payload: ChatRequest,
    ia: Annotated[IaClient, Depends(get_ia_client)],
    repository: Annotated[ConversationRepository, Depends(get_conversation_repository)],
    usuario: Annotated[Usuario, Depends(obtener_usuario_actual)],
) -> StreamingResponse:
    """Abre el stream del chat con el compañero de la conversación."""
    try:
        stream = await start_chat(
            ia, repository, payload.conversation_id, payload.message, usuario
        )
    except EmptyMessageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ConversationForbiddenError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except CompanionInactiveError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except IaTimeoutError as exc:
        raise HTTPException(
            status_code=504, detail="El core de IA tardó demasiado en responder"
        ) from exc
    except IaUnavailableError as exc:
        raise HTTPException(
            status_code=503, detail="El core de IA no está disponible"
        ) from exc
    except IaEmptyResponseError as exc:
        raise HTTPException(
            status_code=502, detail="El core de IA no devolvió contenido"
        ) from exc
    except IaClientError as exc:
        raise HTTPException(
            status_code=502, detail="El core de IA devolvió una respuesta inválida"
        ) from exc
    return StreamingResponse(
        _events(stream), media_type="text/event-stream", headers=SSE_HEADERS
    )
