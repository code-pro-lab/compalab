"""Endpoints de salud del server."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response

from app.modules.health.schemas import HealthResponse
from app.modules.health.service import check_ia
from app.modules.ia.dependencies import get_ia_client
from app.modules.ia.ia_client import IaClient

router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "",
    response_model=HealthResponse,
    summary="Estado del server y del core de IA",
    responses={
        503: {
            "model": HealthResponse,
            "description": "El core de IA no responde",
        }
    },
)
async def health_check(
    response: Response,
    ia: Annotated[IaClient, Depends(get_ia_client)],
) -> HealthResponse:
    """Informa el estado del server y del core de IA."""
    if await check_ia(ia):
        return HealthResponse(status="ok", ia="ok")
    response.status_code = 503
    return HealthResponse(status="ok", ia="error")
