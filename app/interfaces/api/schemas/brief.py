"""Pydantic schemas for brief decode API."""

from dataclasses import asdict
from datetime import datetime
from typing import List
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.brief_decode_result import BriefDecodeResult, BriefRisk
from app.domain.models.brief_run import BriefRun
from app.domain.models.brief_run_status import BriefRunStatus
from app.domain.models.risk_severity import RiskSeverity


class DecodeBriefInDto(BaseModel):
    """Request body for decoding a client brief."""

    text: str = Field(..., min_length=1, description="Текст клиентского брифа или задачи")


class BriefRiskOutDto(BaseModel):
    """Risk item in decoded brief output."""

    risk: str = Field(..., description="Описание риска")
    severity: RiskSeverity = Field(..., description="Уровень серьёзности риска")
    reason: str = Field(..., description="Причина или обоснование риска")


class BriefDecodeResultOutDto(BaseModel):
    """Structured brief decode result."""

    summary: str = Field(..., description="Краткое нормализованное резюме запроса")
    goals: List[str] = Field(default_factory=list, description="Цели проекта")
    deliverables: List[str] = Field(default_factory=list, description="Ожидаемые deliverables")
    constraints: List[str] = Field(default_factory=list, description="Ограничения")
    risks: List[BriefRiskOutDto] = Field(default_factory=list, description="Риски")
    clarifying_questions: List[str] = Field(default_factory=list, description="Уточняющие вопросы")
    recommended_next_action: str = Field(..., description="Рекомендуемое следующее действие")

    @classmethod
    def from_domain(cls, entity: BriefDecodeResult) -> "BriefDecodeResultOutDto":
        """Map domain decode result to API DTO."""
        data = asdict(entity)
        data["risks"] = [BriefRiskOutDto.model_validate(asdict(risk)) for risk in entity.risks]
        return cls(**data)


class BriefRunErrorOutDto(BaseModel):
    """Safe error payload for failed brief decode runs."""

    code: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Безопасное сообщение об ошибке")


class DecodeBriefOutDto(BaseModel):
    """Response body for brief decode endpoint."""

    run_id: UUID = Field(..., description="Идентификатор decode run")
    status: BriefRunStatus = Field(..., description="Статус decode run")
    result: BriefDecodeResultOutDto | None = Field(None, description="Структурированный результат")
    error: BriefRunErrorOutDto | None = Field(None, description="Ошибка decode run")


class BriefRunOutDto(BaseModel):
    """Response body for loading a stored brief decode run."""

    model_config = ConfigDict(from_attributes=True)

    run_id: UUID = Field(..., description="Идентификатор decode run")
    status: BriefRunStatus = Field(..., description="Статус decode run")
    input_text: str = Field(..., description="Исходный текст брифа")
    result: BriefDecodeResultOutDto | None = Field(None, description="Структурированный результат")
    raw_provider_output: str | None = Field(None, description="Сырой ответ LLM provider")
    error: BriefRunErrorOutDto | None = Field(None, description="Ошибка decode run")
    created_at: datetime | None = Field(None, description="Время создания")
    updated_at: datetime | None = Field(None, description="Время обновления")

    @classmethod
    def from_domain(cls, entity: BriefRun) -> "BriefRunOutDto":
        """Map domain brief run to API DTO."""
        result = BriefDecodeResultOutDto.from_domain(entity.structured_result) if entity.structured_result else None
        error = None
        if entity.error_code and entity.error_message:
            error = BriefRunErrorOutDto(code=entity.error_code, message=entity.error_message)
        return cls(
            run_id=entity.id,  # type: ignore[arg-type]
            status=entity.status,
            input_text=entity.input_text,
            result=result,
            raw_provider_output=entity.raw_provider_output,
            error=error,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
