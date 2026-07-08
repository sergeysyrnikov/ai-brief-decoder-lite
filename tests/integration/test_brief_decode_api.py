from unittest.mock import AsyncMock
from uuid import uuid4

from fastapi.testclient import TestClient

from app.application.services.brief_decode_service import DecodeBriefResult
from app.domain.exceptions import LLMUnavailableError
from app.domain.models.brief_decode_result import BriefDecodeResult, BriefRisk
from app.domain.models.brief_run import BriefRun
from app.domain.models.brief_run_status import BriefRunStatus
from app.domain.models.risk_severity import RiskSeverity


def test_decode_brief_api_happy_path(client: TestClient, container) -> None:
    run_id = uuid4()
    mock_service = AsyncMock()
    mock_service.decode_brief.return_value = DecodeBriefResult(
        run_id=run_id,
        status=BriefRunStatus.COMPLETED,
        structured_result=BriefDecodeResult(
            summary="Summary",
            goals=["Goal"],
            deliverables=["Landing page"],
            constraints=["Budget"],
            risks=[BriefRisk(risk="Timeline", severity=RiskSeverity.HIGH, reason="Short deadline")],
            clarifying_questions=["Audience?"],
            recommended_next_action="Schedule call",
        ),
    )

    with container.brief_decode_service.override(mock_service):
        response = client.post(
            "/v1/briefs/decode",
            json={"text": "Need landing page"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["run_id"] == str(run_id)
    assert data["status"] == "completed"
    assert data["result"]["summary"] == "Summary"
    mock_service.decode_brief.assert_awaited_once()


def test_get_brief_run_api(client: TestClient, container) -> None:
    run_id = uuid4()
    mock_service = AsyncMock()
    mock_service.get_run.return_value = BriefRun(
        id=run_id,
        status=BriefRunStatus.COMPLETED,
        input_text="Need landing page",
        structured_result=BriefDecodeResult(
            summary="Summary",
            recommended_next_action="Call",
        ),
        raw_provider_output='{"summary":"Summary"}',
    )

    with container.brief_decode_service.override(mock_service):
        response = client.get(f"/v1/briefs/runs/{run_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["run_id"] == str(run_id)
    assert data["input_text"] == "Need landing page"
    mock_service.get_run.assert_awaited_once()


def test_decode_brief_api_provider_failure(client: TestClient, container) -> None:
    mock_service = AsyncMock()
    mock_service.decode_brief.side_effect = LLMUnavailableError(reason="fake provider failure")

    with container.brief_decode_service.override(mock_service):
        response = client.post(
            "/v1/briefs/decode",
            json={"text": "Need landing page"},
        )

    assert response.status_code == 502
    data = response.json()
    assert data["error"]["code"] == "LLM_UNAVAILABLE"
