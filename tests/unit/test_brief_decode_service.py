import json
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.application.services.brief_decode_service import BriefDecodeService, DecodeBriefCommand
from app.core.config.llm import FakeLlmMode, LlmSettings
from app.domain.exceptions import BriefDecodeValidationError, LLMUnavailableError
from app.domain.models.brief_run_status import BriefRunStatus
from app.infrastructure.llm.fake_llm_provider import FakeLlmProvider


@pytest.mark.asyncio
async def test_decode_brief_happy_path(mocker) -> None:
    run_id = uuid4()
    mock_uow = AsyncMock()
    mock_uow.brief_runs.save = AsyncMock(return_value=run_id)
    mock_uow.__aenter__ = AsyncMock(return_value=mock_uow)
    mock_uow.__aexit__ = AsyncMock(return_value=None)
    mocker.patch(
        "app.application.services.brief_decode_service.SqlAlchemyUnitOfWork",
        return_value=mock_uow,
    )

    service = BriefDecodeService(
        llm_provider=FakeLlmProvider(LlmSettings(fake_mode=FakeLlmMode.VALID)),
        db=AsyncMock(),
    )

    result = await service.decode_brief(DecodeBriefCommand(text="Need landing page"))

    assert result.run_id == run_id
    assert result.status == BriefRunStatus.COMPLETED
    assert result.structured_result is not None
    assert result.structured_result.summary


@pytest.mark.asyncio
async def test_decode_brief_persists_failed_run_on_provider_error(mocker) -> None:
    run_id = uuid4()
    mock_uow = AsyncMock()
    mock_uow.brief_runs.save = AsyncMock(return_value=run_id)
    mock_uow.__aenter__ = AsyncMock(return_value=mock_uow)
    mock_uow.__aexit__ = AsyncMock(return_value=None)
    mocker.patch(
        "app.application.services.brief_decode_service.SqlAlchemyUnitOfWork",
        return_value=mock_uow,
    )

    service = BriefDecodeService(
        llm_provider=FakeLlmProvider(LlmSettings(fake_mode=FakeLlmMode.PROVIDER_FAILURE)),
        db=AsyncMock(),
    )

    with pytest.raises(LLMUnavailableError):
        await service.decode_brief(DecodeBriefCommand(text="Need landing page"))

    assert mock_uow.brief_runs.save.await_count >= 2


@pytest.mark.asyncio
async def test_decode_brief_persists_failed_run_on_validation_error(mocker) -> None:
    run_id = uuid4()
    mock_uow = AsyncMock()
    mock_uow.brief_runs.save = AsyncMock(return_value=run_id)
    mock_uow.__aenter__ = AsyncMock(return_value=mock_uow)
    mock_uow.__aexit__ = AsyncMock(return_value=None)
    mocker.patch(
        "app.application.services.brief_decode_service.SqlAlchemyUnitOfWork",
        return_value=mock_uow,
    )

    service = BriefDecodeService(
        llm_provider=FakeLlmProvider(LlmSettings(fake_mode=FakeLlmMode.MALFORMED_JSON)),
        db=AsyncMock(),
    )

    with pytest.raises(BriefDecodeValidationError):
        await service.decode_brief(DecodeBriefCommand(text="Need landing page"))

    assert mock_uow.brief_runs.save.await_count >= 2
