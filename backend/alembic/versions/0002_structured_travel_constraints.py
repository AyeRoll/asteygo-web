"""Add structured dealbreakers for optimizer hard constraints."""

from alembic import op
import sqlalchemy as sa

revision = "0002_structured_constraints"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "travel_preferences",
        sa.Column("excluded_destinations", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column(
        "travel_preferences",
        sa.Column("required_accommodation_tags", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column(
        "travel_preferences",
        sa.Column("excluded_transport_modes", sa.JSON(), nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    op.drop_column("travel_preferences", "excluded_transport_modes")
    op.drop_column("travel_preferences", "required_accommodation_tags")
    op.drop_column("travel_preferences", "excluded_destinations")
