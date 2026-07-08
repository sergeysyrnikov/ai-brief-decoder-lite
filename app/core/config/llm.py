"""LLM provider settings."""

from enum import StrEnum

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LlmProviderType(StrEnum):
    """Supported LLM provider backends."""

    FAKE = "fake"
    OPENROUTER = "openrouter"


class FakeLlmMode(StrEnum):
    """Fake provider response modes for local development and tests."""

    VALID = "valid"
    MALFORMED_JSON = "malformed_json"
    MISSING_FIELDS = "missing_fields"
    INVALID_SEVERITY = "invalid_severity"
    PROVIDER_FAILURE = "provider_failure"
    TIMEOUT = "timeout"


class LlmSettings(BaseSettings):
    """Settings for selecting and configuring the LLM provider."""

    model_config = SettingsConfigDict(env_prefix="LLM_", case_sensitive=False, extra="ignore")

    provider: LlmProviderType = Field(LlmProviderType.FAKE, description="Активный LLM provider")
    fake_mode: FakeLlmMode = Field(FakeLlmMode.VALID, description="Режим fake provider")
