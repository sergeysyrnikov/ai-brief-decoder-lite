"""Revision ID: 2026_07_08_15_10_00
Revises:
Create Date: 2026-07-08 15:10:00
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "2026_07_08_15_10_00"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

brief_run_status = postgresql.ENUM(
    "pending",
    "completed",
    "failed",
    name="brief_run_status",
    create_type=False,
)


def upgrade() -> None:
    op.execute("CREATE TYPE brief_run_status AS ENUM ('pending', 'completed', 'failed')")
    op.create_table(
        "brief_runs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column(
            "status",
            brief_run_status,
            nullable=False,
        ),
        sa.Column("input_text", sa.Text(), nullable=False),
        sa.Column("structured_result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("raw_provider_output", sa.Text(), nullable=True),
        sa.Column("error_code", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("brief_runs")
    op.execute("DROP TYPE brief_run_status")
