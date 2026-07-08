"""Brief decode application service."""

from dataclasses import dataclass
from uuid import UUID

from app.application.brief_decode_parser import BRIEF_DECODE_SYSTEM_PROMPT, parse_brief_decode_result
from app.domain.exceptions import BriefDecodeValidationError, EntityNotFoundError, LLMUnavailableError
from app.domain.interfaces.llm.llm_provider import ILlmProvider
from app.domain.models.brief_decode_result import BriefDecodeResult
from app.domain.models.brief_run import BriefRun
from app.domain.models.brief_run_status import BriefRunStatus
from app.infrastructure.persistence.database import DatabaseManager
from app.infrastructure.persistence.sqlalchemy_unit_of_work import SqlAlchemyUnitOfWork


@dataclass(frozen=True)
class DecodeBriefCommand:
    """Command to decode a client brief."""

    text: str


@dataclass(frozen=True)
class GetBriefRunCommand:
    """Command to load a stored brief decode run."""

    run_id: UUID


@dataclass(frozen=True)
class DecodeBriefResult:
    """Result of a brief decode operation."""

    run_id: UUID
    status: BriefRunStatus
    structured_result: BriefDecodeResult | None = None
    error_code: str | None = None
    error_message: str | None = None


class BriefDecodeService:
    """Orchestrates brief decoding, validation, and persistence."""

    def __init__(self, llm_provider: ILlmProvider, db: DatabaseManager) -> None:
        self._llm_provider = llm_provider
        self._db = db

    async def decode_brief(self, command: DecodeBriefCommand) -> DecodeBriefResult:
        """Decode a brief, persist the run, and return the final state."""
        run = BriefRun(status=BriefRunStatus.PENDING, input_text=command.text)
        stored_error: LLMUnavailableError | BriefDecodeValidationError | None = None

        async with SqlAlchemyUnitOfWork(self._db) as uow:
            run_id = await uow.brief_runs.save(run)
            run.id = run_id

            try:
                completion = await self._llm_provider.decode_brief(
                    command.text,
                    system_prompt=BRIEF_DECODE_SYSTEM_PROMPT,
                )
                run.raw_provider_output = completion.text
                run.structured_result = parse_brief_decode_result(completion.text)
                run.status = BriefRunStatus.COMPLETED
            except LLMUnavailableError as exc:
                run.status = BriefRunStatus.FAILED
                run.error_code = exc.code
                run.error_message = exc.message
                stored_error = exc
            except BriefDecodeValidationError as exc:
                run.status = BriefRunStatus.FAILED
                run.error_code = exc.code
                run.error_message = exc.message
                stored_error = exc
            else:
                await uow.brief_runs.save(run)

            if run.status == BriefRunStatus.FAILED:
                await uow.brief_runs.save(run)

        if stored_error is not None:
            raise stored_error

        return DecodeBriefResult(
            run_id=run_id,
            status=run.status,
            structured_result=run.structured_result,
            error_code=run.error_code,
            error_message=run.error_message,
        )

    async def get_run(self, command: GetBriefRunCommand) -> BriefRun:
        """Load a stored brief decode run by id."""
        async with SqlAlchemyUnitOfWork(self._db) as uow:
            run = await uow.brief_runs.get_by_id(command.run_id)

        if run is None:
            raise EntityNotFoundError(
                message="Brief run not found",
                code="BRIEF_RUN_NOT_FOUND",
            )
        return run
