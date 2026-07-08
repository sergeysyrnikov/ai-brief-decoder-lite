from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.interfaces.repository.repository import IRepository
from app.domain.models.brief_run import BriefRun


class IBriefRunRepository(IRepository[BriefRun], ABC):
    """Domain repository interface for BriefRun entities."""

    @abstractmethod
    async def get_by_id(self, run_id: UUID) -> BriefRun | None:  # pragma: no cover - interface
        ...

