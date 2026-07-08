from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

from app.domain.models.brief_decode_result import BriefDecodeResult
from app.domain.models.brief_run_status import BriefRunStatus


@dataclass
class BriefRun:
    """Domain entity representing a single brief decode run."""

    id: Optional[UUID] = None
    status: BriefRunStatus = BriefRunStatus.PENDING
    input_text: str = ""
    structured_result: Optional[BriefDecodeResult] = None
    raw_provider_output: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

