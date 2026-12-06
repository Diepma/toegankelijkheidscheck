"""A scan's outcome: why it failed, what it found, when it ran.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-06
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("scans", sa.Column("reason", sa.String(32), nullable=True))
    op.add_column("scans", sa.Column("result", postgresql.JSONB(), nullable=True))
    op.add_column("scans", sa.Column("started_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("scans", sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_scans_status", "scans", ["status"])


def downgrade() -> None:
    op.drop_index("ix_scans_status", table_name="scans")
    op.drop_column("scans", "finished_at")
    op.drop_column("scans", "started_at")
    op.drop_column("scans", "result")
    op.drop_column("scans", "reason")
