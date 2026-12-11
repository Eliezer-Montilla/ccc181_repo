
from sqlalchemy import CheckConstraint, Index, text

from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    tickets = db.relationship("Ticket", back_populates="user")


class Service(db.Model):
    __tablename__ = "services"

    __table_args__ = (
        CheckConstraint(
            "avg_minutes > 0",
            name="services_avg_minutes_check"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)

    avg_minutes = db.Column(
        db.Integer,
        nullable=False,
        default=15
    )

    active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    tickets = db.relationship("Ticket", back_populates="service")


class Ticket(db.Model):
    __tablename__ = "tickets"

    __table_args__ = (
        CheckConstraint(
            "status IN ('waiting', 'called', 'served', 'no-show', 'left')",
            name="tickets_status_check"
        ),
        Index(
            "unique_active_ticket_per_service",
            "user_id",
            "service_id",
            unique=True,
            postgresql_where=text(
                "status IN ('waiting', 'called')"
            )
        ),
        # The waiting line per service, in queue order (priority lane first).
        # Partial: only waiting rows. Composite: equality column first, then the sort.
        Index(
            "ix_tickets_waiting",
            "service_id",
            text("is_priority DESC"),
            "created_at",
            "id",
            postgresql_where=text("status = 'waiting'")
        ),
        # The daily summary groups and filters on created_at.
        Index("ix_tickets_created_at", "created_at"),
    )

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    service_id = db.Column(
        db.Integer,
        db.ForeignKey("services.id", ondelete="RESTRICT"),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="waiting"
    )

    is_priority = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now()
    )

    called_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    user = db.relationship("User", back_populates="tickets")
    service = db.relationship("Service", back_populates="tickets")

    @property
    def number(self):
        return self.id

    @property
    def priority(self):
        return self.is_priority

    @property
    def name(self):
        return self.user.name

    @property
    def email(self):
        return self.user.email
