"""add ticket indexes

Revision ID: a1c4e7b92d10
Revises: 6e66e19b7783
"""

from alembic import op
import sqlalchemy as sa


revision = "a1c4e7b92d10"
down_revision = "6e66e19b7783"
branch_labels = None
depends_on = None


def upgrade():
    # Foreign keys are not indexed automatically: joining tickets to users.
    op.create_index("ix_tickets_user_id", "tickets", ["user_id"])

    # The waiting line per service, in queue order. Partial (waiting rows only)
    # and composite (equality column first, then the sort columns).
    op.create_index(
        "ix_tickets_waiting",
        "tickets",
        ["service_id", sa.text("is_priority DESC"), "created_at", "id"],
        postgresql_where=sa.text("status = 'waiting'"),
    )

    # The daily summary groups and filters by date.
    op.create_index("ix_tickets_created_at", "tickets", ["created_at"])


def downgrade():
    op.drop_index("ix_tickets_created_at", table_name="tickets")
    op.drop_index("ix_tickets_waiting", table_name="tickets")
    op.drop_index("ix_tickets_user_id", table_name="tickets")
