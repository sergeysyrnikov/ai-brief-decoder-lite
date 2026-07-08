import json

import pytest

from app.application.brief_decode_parser import parse_brief_decode_result
from app.domain.exceptions import BriefDecodeValidationError


def test_parse_brief_decode_result_accepts_valid_json() -> None:
    payload = {
        "summary": "Summary",
        "goals": ["Goal"],
        "deliverables": ["Page"],
        "constraints": ["Budget"],
        "risks": [{"risk": "Timeline", "severity": "high", "reason": "Short deadline"}],
        "clarifying_questions": ["Audience?"],
        "recommended_next_action": "Call client",
    }

    result = parse_brief_decode_result(json.dumps(payload))

    assert result.summary == "Summary"
    assert result.goals == ["Goal"]
    assert result.risks[0].severity.value == "high"


def test_parse_brief_decode_result_rejects_malformed_json() -> None:
    with pytest.raises(BriefDecodeValidationError, match="malformed JSON"):
        parse_brief_decode_result("not-json")


def test_parse_brief_decode_result_rejects_missing_fields() -> None:
    with pytest.raises(BriefDecodeValidationError, match="failed validation"):
        parse_brief_decode_result(json.dumps({"summary": "Only summary"}))


def test_parse_brief_decode_result_rejects_invalid_severity() -> None:
    payload = {
        "summary": "Summary",
        "goals": [],
        "deliverables": [],
        "constraints": [],
        "risks": [{"risk": "Scope", "severity": "critical", "reason": "Unknown"}],
        "clarifying_questions": [],
        "recommended_next_action": "Review",
    }

    with pytest.raises(BriefDecodeValidationError, match="failed validation"):
        parse_brief_decode_result(json.dumps(payload))
