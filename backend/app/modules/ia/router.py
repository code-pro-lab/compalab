"""Endpoints del módulo de IA."""

from typing import Annotated

import httpx2
from fastapi import APIRouter, Depends, HTTPException

from app.modules.ia.dependencies import get_ia_client
from app.modules.ia.ia_client import IaClient, IaClientError
from app.modules.ia.schemas import ModelsResponse

router = APIRouter(prefix="/modelos", tags=["ia"])


@router.get(
    "",
    response_model=ModelsResponse,
    summary="Lista los modelos disponibles",
    responses={
        502: {"description": "El core de IA devolvió una respuesta inválida"},
        503: {"description": "El core de IA no está disponible"},
        504: {"description": "El core de IA tardó demasiado en responder"},
    },
)
async def list_models(
    ia: Annotated[IaClient, Depends(get_ia_client)],
) -> ModelsResponse:
    """Devuelve los modelos que expone el core de IA."""
    try:
        modelos = await ia.list_models()
    except httpx2.TimeoutException as exc:
        raise HTTPException(
            status_code=504, detail="El core de IA tardó demasiado en responder"
        ) from exc
    except httpx2.HTTPError as exc:
        raise HTTPException(
            status_code=503, detail="El core de IA no está disponible"
        ) from exc
    except IaClientError as exc:
        raise HTTPException(
            status_code=502, detail="El core de IA devolvió una respuesta inválida"
        ) from exc
    return ModelsResponse(modelos=modelos)
