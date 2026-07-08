"""Dependency injection container."""

from dependency_injector import containers, providers

from app.application.services.brief_decode_service import BriefDecodeService
from app.application.services.health_service import HealthService
from app.core.config.llm import LlmSettings
from app.core.config.openrouter import OpenRouterSettings
from app.core.config.settings import settings
from app.core.logging import setup_async_logging
from app.infrastructure.llm.fake_llm_provider import FakeLlmProvider
from app.infrastructure.llm.openrouter_provider import OpenRouterProvider
from app.infrastructure.persistence.database import DatabaseManager


def _llm_provider_name() -> str:
    return settings.llm.provider.value


class Container(containers.DeclarativeContainer):
    """Application DI container."""

    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.interfaces.api.routes.health",
            "app.interfaces.api.routes.base",
            "app.interfaces.api.routes.brief",
            "app.app",
        ],
    )

    config = providers.Configuration()

    db = providers.Singleton(DatabaseManager, db_settings=providers.Object(settings.db))

    logger = providers.Singleton(setup_async_logging)

    llm_settings = providers.Singleton(LlmSettings)
    openrouter_settings = providers.Singleton(OpenRouterSettings)

    fake_llm_provider = providers.Singleton(
        FakeLlmProvider,
        settings=llm_settings,
    )
    openrouter_provider = providers.Singleton(
        OpenRouterProvider,
        settings=openrouter_settings,
        logger=logger,
    )

    llm_provider = providers.Selector(
        _llm_provider_name,
        fake=fake_llm_provider,
        openrouter=openrouter_provider,
    )

    health_service = providers.Factory(
        HealthService,
        db=db,
    )

    brief_decode_service = providers.Factory(
        BriefDecodeService,
        llm_provider=llm_provider,
        db=db,
    )
