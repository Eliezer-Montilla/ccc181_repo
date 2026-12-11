"""CareLine REST API, mounted under /api/v1.

Rules (validation, queue order, allowed status changes) live here on the
server, so the web pages, the Flutter app and Postman all get the same behavior.
"""

from flask import Blueprint, current_app, request, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from extensions import db
from models import Service, Ticket, User
from queries import call_next, queue_position

api = Blueprint("api", __name__, url_prefix="/api/v1")


# --- One error format ----------------------------------------------------------

def problem(status, title, errors=None):
    """Every API error has the same shape: {"title": ..., "status": ..., "errors": {...}}."""
    body = {"title": title, "status": status}
    if errors:
        body["errors"] = errors
    return body, status


@api.errorhandler(HTTPException)
def http_error(e):
    return problem(e.code, e.name)


@api.app_errorhandler(404)
@api.app_errorhandler(405)
def routing_error(e):
    # A wrong URL or method never reaches the blueprint, so catch it app-wide
    # and answer in JSON only for API paths. Other pages keep Flask's HTML page.
    if request.path.startswith(api.url_prefix):
        return problem(e.code, e.name)
    return e


@api.errorhandler(Exception)
def server_error(e):
    db.session.rollback()
    current_app.logger.exception(e)
    return problem(500, "Something went wrong.")


# --- Serializers: the only place that decides which fields leave the server ----

def service_json(s):
    return {"id": s.id, "name": s.name, "avg_minutes": s.avg_minutes, "active": s.active}


def ticket_json(t):
    # The patient's name and email are never returned: lists are public.
    position, in_line = queue_position(t.id)
    return {
        "id": t.id,
        "status": t.status,
        "service_id": t.service_id,
        "service": t.service.name,
        "priority": t.is_priority,
        "position": position,
        "in_line": in_line,
        "created_at": t.created_at.isoformat(),
        "called_at": t.called_at.isoformat() if t.called_at else None,
    }


# --- Services (the setting's own resource: FR-07) --------------------------------

@api.get("/services")
def list_services():
    stmt = db.select(Service).filter_by(active=True).order_by(Service.id)
    return [service_json(s) for s in db.session.scalars(stmt)]


def validate_service(data, partial=False):
    """Return (clean_values, errors). With partial=True, missing fields are fine."""
    errors, clean = {}, {}

    if "name" in data or not partial:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 60:
            errors["name"] = "Required, 1 to 60 characters."
        else:
            clean["name"] = name.strip()

    if "avg_minutes" in data or not partial:
        minutes = data.get("avg_minutes", 15 if not partial else None)
        if not isinstance(minutes, int) or isinstance(minutes, bool) or minutes <= 0:
            errors["avg_minutes"] = "Must be a whole number greater than zero."
        else:
            clean["avg_minutes"] = minutes

    if "active" in data:
        if not isinstance(data["active"], bool):
            errors["active"] = "Must be true or false."
        else:
            clean["active"] = data["active"]

    return clean, errors


@api.post("/services")
def create_service():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")
    clean, errors = validate_service(data)
    if errors:
        return problem(422, "Invalid service.", errors)
    s = Service(**clean)
    db.session.add(s)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return problem(409, "A service with that name already exists.")
    return service_json(s), 201, {"Location": url_for("api.get_service", service_id=s.id)}


@api.get("/services/<int:service_id>")
def get_service(service_id):
    return service_json(db.get_or_404(Service, service_id))


@api.patch("/services/<int:service_id>")
def update_service(service_id):
    s = db.get_or_404(Service, service_id)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")
    clean, errors = validate_service(data, partial=True)
    if errors:
        return problem(422, "Invalid service.", errors)
    if not clean:
        return problem(422, "Invalid service.",
                       {"body": "Send at least one of name, avg_minutes, active."})
    for key, value in clean.items():
        setattr(s, key, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return problem(409, "A service with that name already exists.")
    return service_json(s)


# --- Tickets: read ---------------------------------------------------------------

STATUSES = {"waiting", "called", "served", "no-show", "left"}


@api.get("/tickets")
def list_tickets():
    status = request.args.get("status", "waiting")
    if status not in STATUSES:
        return problem(400, f"Unknown status '{status}'.")
    limit = min(max(request.args.get("limit", 20, type=int), 1), 100)
    offset = max(request.args.get("offset", 0, type=int), 0)
    base = db.select(Ticket).filter_by(status=status)
    service_id = request.args.get("service_id", type=int)
    if service_id:
        base = base.filter_by(service_id=service_id)
    total = db.session.scalar(db.select(func.count()).select_from(base.subquery()))
    items = db.session.scalars(
        base.order_by(Ticket.is_priority.desc(), Ticket.created_at, Ticket.id)
        .limit(limit).offset(offset)).all()
    return {"items": [ticket_json(t) for t in items],
            "total": total, "limit": limit, "offset": offset}


@api.get("/tickets/<int:ticket_id>")
def get_ticket(ticket_id):
    return ticket_json(db.get_or_404(Ticket, ticket_id))


# --- Tickets: create, change, delete ---------------------------------------------

def validate_ticket(data):
    errors = {}
    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 60:
        errors["name"] = "Required, up to 60 characters."
    email = data.get("email")
    if (not isinstance(email, str) or len(email.strip()) > 120
            or "@" not in email or "." not in email.split("@")[-1]):
        errors["email"] = "Enter a valid email address."
    sid = data.get("service_id")
    if not isinstance(sid, int) or isinstance(sid, bool):
        errors["service_id"] = "Required integer."
    else:
        s = db.session.get(Service, sid)
        if s is None or not s.active:
            errors["service_id"] = "No such service."
    if "priority" in data and not isinstance(data["priority"], bool):
        errors["priority"] = "Must be true or false."
    return errors


@api.post("/tickets")
def create_ticket():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")
    errors = validate_ticket(data)
    if errors:
        return problem(422, "Invalid ticket.", errors)
    email = data["email"].strip().lower()
    user = db.session.scalar(db.select(User).filter_by(email=email))
    if user is None:
        user = User(name=data["name"].strip(), email=email)
    t = Ticket(user=user, service_id=data["service_id"],
               is_priority=data.get("priority", False))
    db.session.add(t)
    try:
        db.session.commit()
    except IntegrityError:
        # unique_active_ticket_per_service: this person is already waiting or
        # called for this service (also covers two identical requests at once).
        db.session.rollback()
        return problem(409, "You already have an active ticket for this service.")
    return ticket_json(t), 201, {"Location": url_for("api.get_ticket", ticket_id=t.id)}


# A small state machine. Anything else is 409 Conflict.
NEXT = {"waiting": {"called", "left"},
        "called": {"served", "no-show", "waiting", "left"}}


@api.patch("/tickets/<int:ticket_id>")
def update_ticket(ticket_id):
    t = db.get_or_404(Ticket, ticket_id)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "status" not in data:
        return problem(422, "Invalid change.", {"status": "Required."})
    new = data["status"]
    if not isinstance(new, str) or new not in STATUSES:
        return problem(422, "Invalid change.", {"status": f"Must be one of {sorted(STATUSES)}."})
    if new not in NEXT.get(t.status, set()):
        return problem(409, f"Cannot go from {t.status} to {new}.")
    t.status = new
    if new == "called":
        t.called_at = func.now()
    elif new == "waiting":
        t.called_at = None  # back in line: do not count it as a finished wait
    try:
        db.session.commit()
    except IntegrityError:
        # Putting a called ticket back to waiting can clash with the same person's
        # newer active ticket for the same service.
        db.session.rollback()
        return problem(409, "This person already has another active ticket for this service.")
    return ticket_json(t)


@api.delete("/tickets/<int:ticket_id>")
def delete_ticket(ticket_id):
    db.session.delete(db.get_or_404(Ticket, ticket_id))
    db.session.commit()
    return "", 204


@api.post("/services/<int:service_id>/call-next")
def api_call_next(service_id):
    db.get_or_404(Service, service_id)
    t = call_next(service_id)
    if t is None:
        return problem(409, "No one is waiting for this service.")
    return ticket_json(t)
