"""Health check routes."""

from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends

from app.application.services.health_service import HealthService
from app.core.di.containers import Container

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    summary="Проверка состояния сервиса",
    description="Возвращает статус API и подключённых зависимостей.",
)
@inject
async def health_check(
    health_service: Annotated[HealthService, Depends(Provide[Container.health_service])],
) -> dict[str, str]:
    """Проверяет доступность API и инфраструктурных зависимостей."""
    return await health_service.check()
