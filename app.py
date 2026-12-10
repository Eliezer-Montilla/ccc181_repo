
"""CareLine: a queue management app for a clinic laboratory (CCC181 Week 4)."""

import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_migrate import Migrate
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Service, User, Ticket

load_dotenv()

app = Flask(__name__)

secret_key = os.getenv("SECRET_KEY")
if not secret_key:
    raise RuntimeError(
        "SECRET_KEY is missing. Add SECRET_KEY to your .env file."
    )

app.config["SECRET_KEY"] = secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate = Migrate(app, db)

APP_NAME = "CareLine"
SETTING = "Clinic Laboratory"

STATUS_LABELS = {
    "waiting": "Waiting",
    "called": "Called",
    "served": "Served",
    "no-show": "No-show",
    "left": "Left",
}


@app.context_processor
def inject_globals():
    return {"app_name": APP_NAME, "setting": SETTING}


# --- Database helpers ----------------------------------------------------

def get_services():
    return Service.query.order_by(Service.id).all()


def get_active_services():
    return (
        Service.query
        .filter_by(active=True)
        .order_by(Service.id)
        .all()
    )


def find_ticket(ticket_id):
    return db.session.get(Ticket, ticket_id)


def queue_order(ticket):
    return (not ticket.is_priority, ticket.id)


def people_ahead(ticket):
    waiting = Ticket.query.filter_by(
        service_id=ticket.service_id,
        status="waiting",
    ).all()

    return sum(
        1 for other in waiting
        if queue_order(other) < queue_order(ticket)
    )


# --- Seed command -------------------------------------------------------

@app.cli.command("seed")
def seed():
    """Add the starting CareLine services if they are not there yet."""

    starting_services = [
        ("Urinalysis", 15),
        ("Blood test", 15),
        ("Vaccinations", 15),
    ]

    added = 0

    try:
        for name, minutes in starting_services:
            existing = db.session.scalar(
                db.select(Service).filter_by(name=name)
            )

            if existing is None:
                db.session.add(
                    Service(
                        name=name,
                        avg_minutes=minutes,
                        active=True,
                    )
                )
                added += 1

        db.session.commit()
        print(f"Services are ready. Added {added} new service(s).")

    except IntegrityError:
        db.session.rollback()
        print("Could not seed services because of a database constraint.")


# --- Patient routes ------------------------------------------------------

@app.get("/")
def index():
    return render_template("index.html")


@app.get("/join")
def join_form():
    return render_template(
        "join.html",
        services=get_active_services(),
        form={},
        errors={},
    )


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    email = form.get("email", "").strip().lower()
    service_id = form.get("service_id", type=int)
    priority = form.get("priority") == "on"

    services = get_active_services()
    errors = {}

    if not name:
        errors["name"] = "Enter your name."
    elif len(name) > 60:
        errors["name"] = "Name must be 60 characters or fewer."

    if "@" not in email or "." not in email.split("@")[-1]:
        errors["email"] = "Enter a valid email address."

    if service_id not in [service.id for service in services]:
        errors["service_id"] = "Choose an available service."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template(
            "join.html",
            services=services,
            form=form,
            errors=errors,
        ), 400

    try:
        user = User.query.filter_by(email=email).first()

        if user is None:
            user = User(name=name, email=email)
            db.session.add(user)
            db.session.flush()

        ticket = Ticket(
            user_id=user.id,
            service_id=service_id,
            is_priority=priority,
            status="waiting",
        )

        db.session.add(ticket)
        db.session.commit()

        flash(
            f"You joined the queue. Your ticket is #{ticket.id}.",
            "success",
        )

        return redirect(url_for("ticket", ticket_id=ticket.id))

    except IntegrityError:
        db.session.rollback()
        flash(
            "This request could not be completed. Please check your information.",
            "danger",
        )
        return redirect(url_for("join_form"))

    except Exception:
        db.session.rollback()
        app.logger.exception("Could not create ticket.")
        flash("Something went wrong. Please try again.", "danger")
        return redirect(url_for("join_form"))


@app.get("/queue/<int:ticket_id>")
def ticket(ticket_id):
    ticket_record = find_ticket(ticket_id)

    if ticket_record is None:
        abort(404)

    return render_template(
        "ticket.html",
        ticket=ticket_record,
        service=ticket_record.service,
        ahead=people_ahead(ticket_record),
        labels=STATUS_LABELS,
    )


@app.post("/queue/<int:ticket_id>/leave")
def leave(ticket_id):
    ticket_record = find_ticket(ticket_id)

    if ticket_record is None:
        abort(404)

    if ticket_record.status in ("waiting", "called"):
        ticket_record.status = "left"
        db.session.commit()

        flash(
            f"You left the queue. Ticket #{ticket_id} is cancelled.",
            "info",
        )

    return redirect(url_for("index"))


@app.get("/queue/<int:ticket_id>/status.json")
def ticket_status(ticket_id):
    ticket_record = find_ticket(ticket_id)

    if ticket_record is None:
        abort(404)

    return {
        "status": ticket_record.status,
        "label": STATUS_LABELS[ticket_record.status],
        "ahead": people_ahead(ticket_record),
    }


# --- Staff dashboard -----------------------------------------------------

@app.get("/staff")
def staff_dashboard():
    service_id = request.args.get("service_id", type=int)

    query = Ticket.query.filter(
        Ticket.status.in_(["waiting", "called"])
    )

    if service_id:
        query = query.filter_by(service_id=service_id)

    queue = sorted(query.all(), key=queue_order)

    services = get_services()
    names = {service.id: service.name for service in services}

    counts = {
        service.id: Ticket.query.filter_by(
            service_id=service.id,
            status="waiting",
        ).count()
        for service in services
    }

    return render_template(
        "staff.html",
        queue=queue,
        services=services,
        names=names,
        selected=service_id,
        counts=counts,
        labels=STATUS_LABELS,
    )


@app.post("/staff/call-next")
def staff_call_next():
    service_id = request.form.get("service_id", type=int)

    query = Ticket.query.filter_by(status="waiting")

    if service_id:
        query = query.filter_by(service_id=service_id)

    next_ticket = min(
        query.all(),
        key=queue_order,
        default=None,
    )

    if next_ticket is None:
        flash("No one is waiting.", "warning")
    else:
        next_ticket.status = "called"
        next_ticket.called_at = datetime.now(timezone.utc)

        db.session.commit()

        flash(
            f"Called ticket #{next_ticket.id} ({next_ticket.user.name}).",
            "info",
        )

    if service_id:
        return redirect(
            url_for("staff_dashboard", service_id=service_id)
        )

    return redirect(url_for("staff_dashboard"))


@app.post("/staff/tickets/<int:ticket_id>/<action>")
def staff_action(ticket_id, action):
    new_status = {
        "call": "called",
        "serve": "served",
        "no-show": "no-show",
    }.get(action)

    ticket_record = find_ticket(ticket_id)

    if ticket_record is None or new_status is None:
        abort(404)

    ticket_record.status = new_status

    if new_status == "called":
        ticket_record.called_at = datetime.now(timezone.utc)

    db.session.commit()

    flash(
        f"Ticket #{ticket_id} marked {new_status}.",
        "info",
    )

    return redirect(url_for("staff_dashboard"))


@app.post("/staff/tickets/<int:ticket_id>/delete")
def staff_delete_ticket(ticket_id):
    ticket_record = find_ticket(ticket_id)

    if ticket_record is None:
        abort(404)

    db.session.delete(ticket_record)
    db.session.commit()

    flash(
        f"Ticket #{ticket_id} was permanently deleted.",
        "warning",
    )

    return redirect(url_for("staff_dashboard"))


# --- Manage Services -----------------------------------------------------

@app.get("/staff/services")
def services_list():
    services = get_services()

    return render_template(
        "services.html",
        services=services,
    )


@app.post("/staff/services/add")
def service_add():
    name = request.form.get("name", "").strip()
    minutes = request.form.get("avg_minutes", type=int)

    if not name or len(name) > 60:
        flash(
            "Service name must be between 1 and 60 characters.",
            "danger",
        )
        return redirect(url_for("services_list"))

    if minutes is None or minutes <= 0:
        flash(
            "Estimated minutes must be greater than zero.",
            "danger",
        )
        return redirect(url_for("services_list"))

    try:
        service = Service(
            name=name,
            avg_minutes=minutes,
        )

        db.session.add(service)
        db.session.commit()

        flash("Service added successfully.", "success")

    except IntegrityError:
        db.session.rollback()
        flash(
            "A service with that name already exists.",
            "danger",
        )

    return redirect(url_for("services_list"))


@app.post("/staff/services/<int:service_id>/edit")
def service_edit(service_id):
    service = db.session.get(Service, service_id)

    if service is None:
        abort(404)

    name = request.form.get("name", "").strip()
    minutes = request.form.get("avg_minutes", type=int)
    active = request.form.get("active") == "on"

    if not name or len(name) > 60:
        flash(
            "Service name must be between 1 and 60 characters.",
            "danger",
        )
        return redirect(url_for("services_list"))

    if minutes is None or minutes <= 0:
        flash(
            "Estimated minutes must be greater than zero.",
            "danger",
        )
        return redirect(url_for("services_list"))

    service.name = name
    service.avg_minutes = minutes
    service.active = active

    try:
        db.session.commit()
        flash("Service updated successfully.", "success")

    except IntegrityError:
        db.session.rollback()
        flash(
            "A service with that name already exists.",
            "danger",
        )

    return redirect(url_for("services_list"))


@app.post("/staff/services/<int:service_id>/delete")
def service_delete(service_id):
    service = db.session.get(Service, service_id)

    if service is None:
        abort(404)

    if service.tickets:
        flash(
            "This service has existing tickets. "
            "Turn it off instead of deleting it.",
            "warning",
        )
        return redirect(url_for("services_list"))

    db.session.delete(service)
    db.session.commit()

    flash("Service deleted successfully.", "success")

    return redirect(url_for("services_list"))


if __name__ == "__main__":
    app.run(debug=True)
