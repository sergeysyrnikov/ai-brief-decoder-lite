"""Fake LLM provider for local development and tests."""

import asyncio
import json

from app.core.config.llm import FakeLlmMode, LlmSettings
from app.domain.exceptions import LLMUnavailableError
from app.domain.interfaces.llm.llm_provider import ILlmProvider
from app.domain.models.llm_completion import LlmCompletionResult, LlmTokenUsage

_VALID_RESPONSE = {
    "summary": "Short normalized summary of the client request",
    "goals": ["Explain the product", "Capture leads"],
    "deliverables": ["Landing page", "Copy suggestions"],
    "constraints": ["Limited budget", "Two-week deadline"],
    "risks": [
        {
            "risk": "Tight timeline",
            "severity": "high",
            "reason": "Only two weeks are available for delivery",
        }
    ],
    "clarifying_questions": ["What is the target audience?"],
    "recommended_next_action": "Schedule a discovery call to confirm scope and budget",
}


class FakeLlmProvider(ILlmProvider):
    """Deterministic fake provider that simulates LLM structured output."""

    def __init__(self, settings: LlmSettings) -> None:
        self._settings = settings

    async def decode_brief(self, brief_text: str, *, system_prompt: str) -> LlmCompletionResult:
        """Return a canned or error response based on configured fake mode."""
        _ = system_prompt

        if self._settings.fake_mode == FakeLlmMode.TIMEOUT:
            await asyncio.sleep(0.01)
            raise LLMUnavailableError(reason="request timed out")

        if self._settings.fake_mode == FakeLlmMode.PROVIDER_FAILURE:
            raise LLMUnavailableError(reason="fake provider failure")

        if self._settings.fake_mode == FakeLlmMode.MALFORMED_JSON:
            return LlmCompletionResult(
                text="not-json",
                tokens=LlmTokenUsage(prompt_tokens=10, completion_tokens=5),
            )

        if self._settings.fake_mode == FakeLlmMode.MISSING_FIELDS:
            payload = {"summary": "Incomplete response"}
            return LlmCompletionResult(
                text=json.dumps(payload),
                tokens=LlmTokenUsage(prompt_tokens=10, completion_tokens=5),
            )

        if self._settings.fake_mode == FakeLlmMode.INVALID_SEVERITY:
            payload = {
                **_VALID_RESPONSE,
                "risks": [{"risk": "Scope creep", "severity": "critical", "reason": "Unclear scope"}],
            }
            return LlmCompletionResult(
                text=json.dumps(payload),
                tokens=LlmTokenUsage(prompt_tokens=10, completion_tokens=5),
            )

        payload = {
            **_VALID_RESPONSE,
            "summary": f"{_VALID_RESPONSE['summary']} ({brief_text[:40].strip()})",
        }
        return LlmCompletionResult(
            text=json.dumps(payload),
            tokens=LlmTokenUsage(prompt_tokens=25, completion_tokens=40),
        )
