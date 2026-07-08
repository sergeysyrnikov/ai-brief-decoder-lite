from __future__ import annotations

from dataclasses import asdict
from typing import Any, Callable
from uuid import UUID

from sqlalchemy import Enum, Text, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.models.brief_decode_result import BriefDecodeResult, BriefRisk
from app.domain.models.brief_run import BriefRun
from app.domain.models.brief_run_status import BriefRunStatus
from app.domain.models.risk_severity import RiskSeverity
from app.infrastructure.persistence.database import Base
from app.infrastructure.persistence.models.mixins import DomainMappingMixin, PrimaryKeyMixin, TimestampsMixin


def _structured_result_to_domain(value: dict[str, Any] | None) -> BriefDecodeResult | None:
    if value is None:
        return None
    risks = [
        BriefRisk(
            risk=item["risk"],
            severity=RiskSeverity(item["severity"]),
            reason=item["reason"],
        )
        for item in value.get("risks", [])
    ]
    return BriefDecodeResult(
        summary=value["summary"],
        goals=value.get("goals", []),
        deliverables=value.get("deliverables", []),
        constraints=value.get("constraints", []),
        risks=risks,
        clarifying_questions=value.get("clarifying_questions", []),
        recommended_next_action=value.get("recommended_next_action", ""),
    )


def _structured_result_from_domain(value: BriefDecodeResult | None) -> dict[str, Any] | None:
    if value is None:
        return None
    payload = asdict(value)
    payload["risks"] = [
        {**risk, "severity": risk["severity"].value if isinstance(risk["severity"], RiskSeverity) else risk["severity"]}
        for risk in payload["risks"]
    ]
    return payload


class BriefRunModel(Base, PrimaryKeyMixin, TimestampsMixin, DomainMappingMixin[BriefRun]):
    """ORM model for brief decode runs."""

    __tablename__ = "brief_runs"
    __domain_cls__ = BriefRun
    __to_domain_converters__: dict[str, Callable[[Any], Any]] = {
        "status": lambda value: BriefRunStatus(value),
        "structured_result": _structured_result_to_domain,
    }
    __from_domain_converters__: dict[str, Callable[[Any], Any]] = {
        "status": lambda value: value.value if isinstance(value, BriefRunStatus) else value,
        "structured_result": _structured_result_from_domain,
    }

    status: Mapped[BriefRunStatus] = mapped_column(
        Enum(
            BriefRunStatus,
            name="brief_run_status",
            values_callable=lambda cls: [member.value for member in cls],
        ),
        nullable=False,
    )
    input_text: Mapped[str] = mapped_column(Text, nullable=False)
    structured_result: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    raw_provider_output: Mapped[str | None] = mapped_column(Text)
    error_code: Mapped[str | None] = mapped_column(Text)
    error_message: Mapped[str | None] = mapped_column(Text)
