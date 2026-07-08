from dataclasses import dataclass, field
from typing import List

from app.domain.models.risk_severity import RiskSeverity


@dataclass(frozen=True)
class BriefRisk:
    """Single identified risk in the client brief."""

    risk: str
    severity: RiskSeverity
    reason: str


@dataclass(frozen=True)
class BriefDecodeResult:
    """Structured interpretation of the client brief."""

    summary: str
    goals: List[str] = field(default_factory=list)
    deliverables: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    risks: List[BriefRisk] = field(default_factory=list)
    clarifying_questions: List[str] = field(default_factory=list)
    recommended_next_action: str = ""

