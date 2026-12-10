
"""initial database schema

Revision ID: 03d917df3307
Revises:
"""

from alembic import op
import sqlalchemy as sa


revision = "03d917df3307"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Users table
    op.create_table(
        "users",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(always=True),
            primary_key=True
        ),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("email", sa.String(120), nullable=False),
        sa.UniqueConstraint("email", name="users_email_key"),
    )

    # Services table (active is added in the second migration)
    op.create_table(
        "services",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(always=True),
            primary_key=True
        ),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column(
            "avg_minutes",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("15")
        ),
        sa.UniqueConstraint("name", name="services_name_key"),
        sa.CheckConstraint(
            "avg_minutes > 0",
            name="services_avg_minutes_check"
        ),
    )

    # Tickets table
    op.create_table(
        "tickets",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(always=True),
            primary_key=True
        ),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("service_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default=sa.text("'waiting'")
        ),
        sa.Column(
            "is_priority",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false")
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now()
        ),
        sa.Column(
            "called_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="tickets_user_id_fkey",
            ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["service_id"],
            ["services.id"],
            name="tickets_service_id_fkey",
            ondelete="RESTRICT"
        ),
        sa.CheckConstraint(
            "status IN ('waiting', 'called', 'served', 'no-show', 'left')",
            name="tickets_status_check"
        ),
    )

    # Only one active ticket per user for each service
    op.create_index(
        "unique_active_ticket_per_service",
        "tickets",
        ["user_id", "service_id"],
        unique=True,
        postgresql_where=sa.text(
            "status IN ('waiting', 'called')"
        )
    )


def downgrade():
    op.drop_index(
        "unique_active_ticket_per_service",
        table_name="tickets"
    )

    op.drop_table("tickets")
    op.drop_table("services")
    op.drop_table("users")
