"""Persist traveler blackout date ranges."""

from alembic import op
import sqlalchemy as sa

revision = "0003_unavailable_dates"
down_revision = "0002_structured_constraints"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "travel_preferences",
        sa.Column("unavailable_dates", sa.JSON(), nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    op.drop_column("travel_preferences", "unavailable_dates")
