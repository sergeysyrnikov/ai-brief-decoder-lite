"""SQLAlchemy repository for brief decode runs."""

from uuid import UUID

from sqlalchemy import select

from app.domain.interfaces.repository.brief_run_repository import IBriefRunRepository
from app.domain.models.brief_run import BriefRun
from app.infrastructure.persistence.base_repository import BaseRepository
from app.infrastructure.persistence.models.brief_run import BriefRunModel


class BriefRunRepository(BaseRepository, IBriefRunRepository):
    """Persistence adapter for BriefRun entities."""

    async def save(self, item: BriefRun) -> UUID:
        if item.id is None:
            model = BriefRunModel.from_domain(item)
            self._session.add(model)
            await self._session.flush()
            await self._session.refresh(model)
            return model.id

        result = await self._session.execute(select(BriefRunModel).where(BriefRunModel.id == item.id))
        model = result.scalar_one_or_none()
        if model is None:
            model = BriefRunModel.from_domain(item)
            self._session.add(model)
        else:
            model.status = item.status
            model.input_text = item.input_text
            model.structured_result = BriefRunModel.__from_domain_converters__["structured_result"](
                item.structured_result
            )
            model.raw_provider_output = item.raw_provider_output
            model.error_code = item.error_code
            model.error_message = item.error_message

        await self._session.flush()
        await self._session.refresh(model)
        return model.id

    async def get_by_id(self, _id: UUID) -> BriefRun | None:
        result = await self._session.execute(select(BriefRunModel).where(BriefRunModel.id == _id))
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return model.to_domain()
