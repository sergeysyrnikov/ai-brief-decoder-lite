"""Pydantic validation and domain mapping for brief decode structured output."""

import json
from typing import List

from pydantic import BaseModel, Field, ValidationError

from app.domain.exceptions import BriefDecodeValidationError
from app.domain.models.brief_decode_result import BriefDecodeResult, BriefRisk
from app.domain.models.risk_severity import RiskSeverity

BRIEF_DECODE_SYSTEM_PROMPT = (
    "You are an assistant that decodes client briefs into structured JSON. "
    "Return only valid JSON with keys: summary, goals, deliverables, constraints, risks, "
    "clarifying_questions, recommended_next_action. "
    "Each risk must contain risk, severity, and reason. "
    "severity must be one of: low, medium, high."
)


class BriefRiskSchema(BaseModel):
    """Validated risk item from LLM output."""

    risk: str
    severity: RiskSeverity
    reason: str


class BriefDecodeResultSchema(BaseModel):
    """Validated structured brief decode result from LLM output."""

    summary: str
    goals: List[str] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    risks: List[BriefRiskSchema] = Field(default_factory=list)
    clarifying_questions: List[str] = Field(default_factory=list)
    recommended_next_action: str


def parse_brief_decode_result(raw_text: str) -> BriefDecodeResult:
    """Parse and validate raw LLM JSON output into a domain result."""
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise BriefDecodeValidationError("LLM returned malformed JSON") from exc

    try:
        validated = BriefDecodeResultSchema.model_validate(data)
    except ValidationError as exc:
        raise BriefDecodeValidationError("LLM structured output failed validation") from exc

    return BriefDecodeResult(
        summary=validated.summary,
        goals=validated.goals,
        deliverables=validated.deliverables,
        constraints=validated.constraints,
        risks=[
            BriefRisk(risk=item.risk, severity=item.severity, reason=item.reason)
            for item in validated.risks
        ],
        clarifying_questions=validated.clarifying_questions,
        recommended_next_action=validated.recommended_next_action,
    )
