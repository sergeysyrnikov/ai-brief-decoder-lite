import json

import pytest

from app.core.config.llm import FakeLlmMode, LlmSettings
from app.domain.exceptions import LLMUnavailableError
from app.infrastructure.llm.fake_llm_provider import FakeLlmProvider


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mode",
    [
        FakeLlmMode.VALID,
        FakeLlmMode.MALFORMED_JSON,
        FakeLlmMode.MISSING_FIELDS,
        FakeLlmMode.INVALID_SEVERITY,
    ],
)
async def test_fake_llm_provider_returns_text_for_non_failure_modes(mode: FakeLlmMode) -> None:
    provider = FakeLlmProvider(LlmSettings(fake_mode=mode))

    result = await provider.decode_brief("Brief text", system_prompt="prompt")

    assert isinstance(result.text, str)


@pytest.mark.asyncio
async def test_fake_llm_provider_valid_mode_returns_json() -> None:
    provider = FakeLlmProvider(LlmSettings(fake_mode=FakeLlmMode.VALID))

    result = await provider.decode_brief("Brief text", system_prompt="prompt")

    payload = json.loads(result.text)
    assert "summary" in payload
    assert "goals" in payload


@pytest.mark.asyncio
async def test_fake_llm_provider_provider_failure_raises() -> None:
    provider = FakeLlmProvider(LlmSettings(fake_mode=FakeLlmMode.PROVIDER_FAILURE))

    with pytest.raises(LLMUnavailableError):
        await provider.decode_brief("Brief text", system_prompt="prompt")


@pytest.mark.asyncio
async def test_fake_llm_provider_timeout_raises() -> None:
    provider = FakeLlmProvider(LlmSettings(fake_mode=FakeLlmMode.TIMEOUT))

    with pytest.raises(LLMUnavailableError, match="timed out"):
        await provider.decode_brief("Brief text", system_prompt="prompt")
