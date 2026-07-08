from unittest.mock import AsyncMock

import httpx
import pytest

from app.core.config.openrouter import OpenRouterSettings
from app.domain.exceptions import LLMUnavailableError
from app.infrastructure.llm.openrouter_provider import OpenRouterProvider, _extract_upstream_error_message


@pytest.fixture
def mock_logger() -> AsyncMock:
    logger = AsyncMock()
    logger.warning = AsyncMock()
    return logger


def test_extract_upstream_error_message_parses_openrouter_json() -> None:
    response = httpx.Response(
        401,
        json={"error": {"message": "Missing Authentication header", "code": 401}},
    )

    assert _extract_upstream_error_message(response) == "Missing Authentication header"


@pytest.mark.asyncio
async def test_decode_brief_raises_when_api_key_not_configured(mock_logger: AsyncMock) -> None:
    provider = OpenRouterProvider(OpenRouterSettings(api_key=""), logger=mock_logger)

    with pytest.raises(LLMUnavailableError, match="openrouter_api_key_missing"):
        await provider.decode_brief("brief", system_prompt="prompt")

    mock_logger.warning.assert_awaited_once()


@pytest.mark.asyncio
async def test_decode_brief_primary_success(mock_logger: AsyncMock, mocker) -> None:
    provider = OpenRouterProvider(OpenRouterSettings(api_key="test-key"), logger=mock_logger)
    response = httpx.Response(
        200,
        json={
            "choices": [{"message": {"content": '{"summary":"ok"}'}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1},
        },
        request=httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions"),
    )
    post_mock = mocker.patch(
        "app.infrastructure.llm.openrouter_provider.httpx.AsyncClient.post",
        return_value=response,
    )

    result = await provider.decode_brief("brief", system_prompt="prompt")

    assert result.text == '{"summary":"ok"}'
    assert post_mock.await_count == 1
    assert post_mock.call_args.kwargs["json"]["model"] == "google/gemini-2.5-flash-lite"


@pytest.mark.asyncio
async def test_decode_brief_primary_timeout_uses_fallback(mock_logger: AsyncMock, mocker) -> None:
    provider = OpenRouterProvider(OpenRouterSettings(api_key="test-key"), logger=mock_logger)
    response = httpx.Response(
        200,
        json={
            "choices": [{"message": {"content": '{"summary":"fallback"}'}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1},
        },
        request=httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions"),
    )

    async def _post_side_effect(*args, **kwargs):
        if kwargs["json"]["model"] == "google/gemini-2.5-flash-lite":
            raise httpx.TimeoutException("timeout")
        return response

    post_mock = mocker.patch(
        "app.infrastructure.llm.openrouter_provider.httpx.AsyncClient.post",
        side_effect=_post_side_effect,
    )

    result = await provider.decode_brief("brief", system_prompt="prompt")

    assert result.text == '{"summary":"fallback"}'
    assert post_mock.await_count == 2
    assert post_mock.await_args_list[1].kwargs["json"]["model"] == "openai/gpt-4o-mini"


@pytest.mark.asyncio
async def test_decode_brief_both_timeouts_raise(mock_logger: AsyncMock, mocker) -> None:
    provider = OpenRouterProvider(OpenRouterSettings(api_key="test-key"), logger=mock_logger)
    mocker.patch(
        "app.infrastructure.llm.openrouter_provider.httpx.AsyncClient.post",
        side_effect=httpx.TimeoutException("timeout"),
    )

    with pytest.raises(LLMUnavailableError, match="timed out"):
        await provider.decode_brief("brief", system_prompt="prompt")


@pytest.mark.asyncio
async def test_decode_brief_http_500_does_not_fallback(mock_logger: AsyncMock, mocker) -> None:
    provider = OpenRouterProvider(OpenRouterSettings(api_key="test-key"), logger=mock_logger)
    response = httpx.Response(
        500,
        text="server error",
        request=httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions"),
    )
    post_mock = mocker.patch(
        "app.infrastructure.llm.openrouter_provider.httpx.AsyncClient.post",
        return_value=response,
    )

    with pytest.raises(LLMUnavailableError, match="HTTP 500"):
        await provider.decode_brief("brief", system_prompt="prompt")

    assert post_mock.await_count == 1
