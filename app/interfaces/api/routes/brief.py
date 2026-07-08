"""Brief decode routes."""

from typing import Annotated
from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Path, status

from app.application.services.brief_decode_service import (
    BriefDecodeService,
    DecodeBriefCommand,
    GetBriefRunCommand,
)
from app.core.di.containers import Container
from app.interfaces.api.schemas.brief import (
    BriefRunErrorOutDto,
    BriefRunOutDto,
    DecodeBriefInDto,
    DecodeBriefOutDto,
    BriefDecodeResultOutDto,
)

router = APIRouter(
    prefix="/briefs",
    tags=["briefs"],
)


def _to_decode_out_dto(result) -> DecodeBriefOutDto:
    return DecodeBriefOutDto(
        run_id=result.run_id,
        status=result.status,
        result=BriefDecodeResultOutDto.from_domain(result.structured_result)
        if result.structured_result
        else None,
        error=BriefRunErrorOutDto(code=result.error_code, message=result.error_message)
        if result.error_code and result.error_message
        else None,
    )


@router.post(
    "/decode",
    response_model=DecodeBriefOutDto,
    status_code=status.HTTP_200_OK,
    summary="Декодировать клиентский бриф",
    description="Принимает текст брифа, вызывает LLM provider и возвращает структурированный результат.",
)
@inject
async def decode_brief(
    payload: DecodeBriefInDto,
    service: Annotated[BriefDecodeService, Depends(Provide[Container.brief_decode_service])],
) -> DecodeBriefOutDto:
    """Декодирует клиентский бриф через LLM и сохраняет decode run."""
    result = await service.decode_brief(DecodeBriefCommand(text=payload.text))
    return _to_decode_out_dto(result)


@router.get(
    "/runs/{run_id}",
    response_model=BriefRunOutDto,
    status_code=status.HTTP_200_OK,
    summary="Получить decode run",
    description="Возвращает сохранённый decode run по идентификатору.",
)
@inject
async def get_brief_run(
    run_id: Annotated[UUID, Path(..., description="Идентификатор decode run")],
    service: Annotated[BriefDecodeService, Depends(Provide[Container.brief_decode_service])],
) -> BriefRunOutDto:
    """Возвращает сохранённый decode run."""
    run = await service.get_run(GetBriefRunCommand(run_id=run_id))
    return BriefRunOutDto.from_domain(run)
