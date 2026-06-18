from __future__ import annotations

from fastapi import APIRouter

from src.api.rest.health_response import (
    HealthResponse,
)

router = APIRouter(
    prefix="",
    tags=["health"],
)


@router.get(
    "/health",
    response_model=HealthResponse,
)
async def health() -> HealthResponse:
    return HealthResponse(
        status="UP",
        service="product",
        version="0.1.0",
    )