
"""add active column to services

Revision ID: 6e66e19b7783
Revises: 03d917df3307
"""

from alembic import op
import sqlalchemy as sa


revision = "6e66e19b7783"
down_revision = "03d917df3307"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "services",
        sa.Column(
            "active",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true")
        )
    )


def downgrade():
    op.drop_column("services", "active")
