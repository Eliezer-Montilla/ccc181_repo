"""CareLine: a queue management app for a clinic laboratory (CCC181 Week 3).

Run it with:
    flask --app app run --debug
then open http://127.0.0.1:5000

Tickets live in a Python list for now; Week 4 moves them into PostgreSQL.
"""
from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable

APP_NAME = "CareLine"
SETTING = "Clinic Laboratory"


@app.context_processor
def inject_globals():
    return {"app_name": APP_NAME, "setting": SETTING}


# --- Clinic laboratory data ---
SERVICES = [
    {"id": 1, "name": "Urinalysis"},
    {"id": 2, "name": "Blood test"},
    {"id": 3, "name": "Vaccinations"},
]

# Each ticket: number, name, email, service_id, priority, status
# status is one of: waiting, called, served, no-show
# priority = senior citizen, PWD, pregnant or sick child (served first)
TICKETS = []

STATUS_LABELS = {"waiting": "Waiting", "called": "Called", "served": "Served", "no-show": "No-show"}


# --- Helpers -------------------------------------------------------------
def find_ticket(ticket_id):
    return next((t for t in TICKETS if t["number"] == ticket_id), None)


def queue_order(t):
    """Priority-lane tickets go first, then by ticket number."""
    return (not t["priority"], t["number"])


def people_ahead(t):
    """Count waiting tickets for the same service that come before this one."""
    return sum(1 for x in TICKETS
               if x["service_id"] == t["service_id"]
               and x["status"] == "waiting"
               and queue_order(x) < queue_order(t))


# --- Person waiting ------------------------------------------------------
@app.get("/")
def index():
    return render_template("index.html")


@app.get("/join")
def join_form():
    return render_template("join.html", services=SERVICES, form={}, errors={})


@app.post("/join")
def join():
    form = request.form
    name = form.get("name", "").strip()
    email = form.get("email", "").strip().lower()
    service_id = form.get("service_id", type=int)
    priority = form.get("priority") == "on"

    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    elif len(name) > 60:
        errors["name"] = "Name must be 60 characters or fewer."
    if "@" not in email or "." not in email.split("@")[-1]:
        errors["email"] = "Enter a valid email address, like name@school.edu."
    if service_id not in [s["id"] for s in SERVICES]:
        errors["service_id"] = "Choose a service."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template("join.html", services=SERVICES, form=form, errors=errors), 400

    number = TICKETS[-1]["number"] + 1 if TICKETS else 1
    TICKETS.append({"number": number, "name": name, "email": email,
                    "service_id": service_id, "priority": priority, "status": "waiting"})
    flash(f"You joined the queue. Your ticket is #{number}.", "success")
    return redirect(url_for("ticket", ticket_id=number))


@app.get("/queue/<int:ticket_id>")
def ticket(ticket_id):
    t = find_ticket(ticket_id)
    if t is None:
        abort(404)
    service = next(s for s in SERVICES if s["id"] == t["service_id"])
    return render_template("ticket.html", ticket=t, service=service,
                           ahead=people_ahead(t), labels=STATUS_LABELS)


@app.post("/queue/<int:ticket_id>/leave")
def leave(ticket_id):
    t = find_ticket(ticket_id)
    if t is None:
        abort(404)
    if t["status"] in ("waiting", "called"):
        t["status"] = "no-show"
        flash(f"You left the queue. Ticket #{ticket_id} is cancelled.", "info")
    return redirect(url_for("index"))


@app.get("/queue/<int:ticket_id>/status.json")
def ticket_status(ticket_id):
    t = find_ticket(ticket_id)
    if t is None:
        abort(404)
    return {"status": t["status"], "label": STATUS_LABELS[t["status"]],
            "ahead": people_ahead(t)}


# --- Staff ---------------------------------------------------------------
@app.get("/staff")
def staff_dashboard():
    service_id = request.args.get("service_id", type=int)
    queue = [t for t in TICKETS if t["status"] in ("waiting", "called")]
    if service_id:
        queue = [t for t in queue if t["service_id"] == service_id]
    queue.sort(key=queue_order)
    names = {s["id"]: s["name"] for s in SERVICES}
    # ★ staff feature: how many are waiting per service
    counts = {s["id"]: sum(1 for t in TICKETS
                           if t["service_id"] == s["id"] and t["status"] == "waiting")
              for s in SERVICES}
    return render_template("staff.html", queue=queue, services=SERVICES, names=names,
                           selected=service_id, counts=counts, labels=STATUS_LABELS)


@app.post("/staff/call-next")
def staff_call_next():
    service_id = request.form.get("service_id", type=int)
    waiting = [t for t in TICKETS if t["status"] == "waiting"
               and (not service_id or t["service_id"] == service_id)]
    if not waiting:
        flash("No one is waiting.", "warning")
    else:
        nxt = min(waiting, key=queue_order)
        nxt["status"] = "called"
        flash(f"Called ticket #{nxt['number']} ({nxt['name']}).", "info")
    return redirect(url_for("staff_dashboard", service_id=service_id) if service_id
                    else url_for("staff_dashboard"))


@app.post("/staff/tickets/<int:ticket_id>/<action>")
def staff_action(ticket_id, action):
    new_status = {"call": "called", "serve": "served", "no-show": "no-show"}.get(action)
    t = find_ticket(ticket_id)
    if t is None or new_status is None:
        abort(404)
    t["status"] = new_status
    flash(f"Ticket #{ticket_id} marked {new_status}.", "info")
    return redirect(url_for("staff_dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
