from abc import ABC, abstractmethod

from app.domain.models.llm_completion import LlmCompletionResult


class ILlmProvider(ABC):
    """Abstract LLM provider for brief decoding."""

    @abstractmethod
    async def decode_brief(self, brief_text: str, *, system_prompt: str) -> LlmCompletionResult:
        """Decode a raw client brief into structured text output."""

