"""Endpoints de salud del server."""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health_check() -> dict[str, str]:
    """Devuelve el estado básico del server."""
    return {"status": "ok"}
