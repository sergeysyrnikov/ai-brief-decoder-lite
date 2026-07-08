from enum import StrEnum


class BriefRunStatus(StrEnum):
    """Allowed statuses for brief decode runs."""

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"

