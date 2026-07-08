"""OpenRouter LLM settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class OpenRouterSettings(BaseSettings):
    """Settings for the OpenRouter LLM client."""

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    api_key: str = Field("", alias="OPENROUTER_API_KEY")
    generate_model: str = Field(
        "google/gemini-2.5-flash-lite",
        alias="GENERATE_MODEL",
    )
    generate_model_fallback: str = Field(
        "openai/gpt-4o-mini",
        alias="GENERATE_MODEL_FALLBACK",
    )
    timeout: float = Field(30.0, alias="OPENROUTER_TIMEOUT")
    temperature: float = Field(
        0.2,
        ge=0.0,
        le=2.0,
        alias="OPENROUTER_TEMPERATURE",
        description="Temperature для chat completions",
    )
