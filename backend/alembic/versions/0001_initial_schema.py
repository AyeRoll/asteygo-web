"""Create trips, participants, and travel preferences."""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("destination", sa.String(length=120), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "participants",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("trip_id", sa.Integer(), sa.ForeignKey("trips.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_participants_trip_id", "participants", ["trip_id"])
    op.create_table(
        "travel_preferences",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("participant_id", sa.Integer(), sa.ForeignKey("participants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("budget_min", sa.Integer(), nullable=True),
        sa.Column("budget_max", sa.Integer(), nullable=True),
        sa.Column("available_from", sa.Date(), nullable=True),
        sa.Column("available_to", sa.Date(), nullable=True),
        sa.Column("preferred_destinations", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("activities", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("accommodation", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("transportation", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("dealbreakers", sa.JSON(), nullable=False, server_default="[]"),
        sa.UniqueConstraint("participant_id", name="uq_preferences_participant_id"),
    )


def downgrade() -> None:
    op.drop_table("travel_preferences")
    op.drop_index("ix_participants_trip_id", table_name="participants")
    op.drop_table("participants")
    op.drop_table("trips")
