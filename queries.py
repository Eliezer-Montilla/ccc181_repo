"""SQL queries for CareLine, written with text() and named parameters.

Queue order everywhere is: priority lane first, then first come first served,
then ticket id as the tiebreaker, so the order never changes between loads.
"""

from sqlalchemy import text

from extensions import db
from models import Ticket

# --- Part 2 and 4c: staff dashboard in one query ---------------------------

WAITING_LIST = text("""
    SELECT t.id,
           t.service_id,
           u.name  AS person,
           s.name  AS service,
           t.status,
           t.is_priority,
           t.created_at,
           t.created_at < now() - (
               SELECT AVG(called_at - created_at)
               FROM tickets
               WHERE called_at IS NOT NULL
           ) AS waiting_long
    FROM tickets t
    JOIN users u    ON u.id = t.user_id
    JOIN services s ON s.id = t.service_id
    WHERE t.status IN ('waiting', 'called')
      AND (CAST(:service_id AS integer) IS NULL OR t.service_id = :service_id)
    ORDER BY t.is_priority DESC, t.created_at, t.id
""")


def waiting_list(service_id=None):
    return db.session.execute(WAITING_LIST, {"service_id": service_id}).mappings().all()


# The services and how many are waiting for each: feeds the filter, the badges
# and the Call next buttons in ONE query (it replaces one COUNT query per service).
SERVICES_WITH_COUNTS = text("""
    SELECT s.id, s.name, s.active, COUNT(t.id) AS waiting
    FROM services s
    LEFT JOIN tickets t
           ON t.service_id = s.id AND t.status = 'waiting'
    GROUP BY s.id, s.name, s.active
    ORDER BY s.id
""")


def services_with_counts():
    return db.session.execute(SERVICES_WITH_COUNTS).mappings().all()


# --- Part 3: position in line (window function) ------------------------------

POSITION = text("""
    WITH line AS (
        SELECT id,
               ROW_NUMBER() OVER (
                   PARTITION BY service_id
                   ORDER BY is_priority DESC, created_at, id
               ) AS position,
               COUNT(*) OVER (PARTITION BY service_id) AS in_line
        FROM tickets
        WHERE status = 'waiting'
    )
    SELECT position, in_line FROM line WHERE id = :ticket_id
""")


def queue_position(ticket_id):
    """Return (position, in_line) for a waiting ticket, or (None, None) if it is not waiting."""
    row = db.session.execute(POSITION, {"ticket_id": ticket_id}).first()
    return (row.position, row.in_line) if row else (None, None)


# --- Part 4: reports ----------------------------------------------------------

DAILY_SUMMARY = text("""
    WITH daily AS (
        SELECT (created_at AT TIME ZONE 'Asia/Manila')::date AS day,
               COUNT(*)                                     AS joined,
               COUNT(*) FILTER (WHERE status = 'served')    AS served,
               COUNT(*) FILTER (WHERE status = 'no-show')   AS no_show,
               COUNT(*) FILTER (WHERE status = 'left')      AS left_queue
        FROM tickets
        GROUP BY 1
    )
    SELECT day, joined, served, no_show, left_queue,
           ROUND(100.0 * served / joined, 1) AS served_pct
    FROM daily
    ORDER BY day DESC
    LIMIT 7
""")


def daily_summary():
    return db.session.execute(DAILY_SUMMARY).mappings().all()


SERVICES_TODAY = text("""
    SELECT s.name,
           COUNT(t.id) AS tickets,
           AVG(t.called_at - t.created_at) AS avg_wait
    FROM services s
    LEFT JOIN tickets t
           ON t.service_id = s.id
          AND (t.created_at AT TIME ZONE 'Asia/Manila')::date
              = (now() AT TIME ZONE 'Asia/Manila')::date
    GROUP BY s.name
    ORDER BY tickets DESC, s.name
""")


def services_today():
    return db.session.execute(SERVICES_TODAY).mappings().all()


# Rowena's report (FR-10): patients who left before being served, per service
# and per day. HAVING hides service-days where nobody left.
LEFT_BY_SERVICE = text("""
    SELECT (t.created_at AT TIME ZONE 'Asia/Manila')::date AS day,
           s.name AS service,
           COUNT(*) AS joined,
           COUNT(*) FILTER (WHERE t.status = 'left') AS left_queue,
           ROUND(100.0 * COUNT(*) FILTER (WHERE t.status = 'left') / COUNT(*), 1)
               AS left_pct
    FROM tickets t
    JOIN services s ON s.id = t.service_id
    WHERE t.created_at >= now() - INTERVAL '7 days'
    GROUP BY 1, s.name
    HAVING COUNT(*) FILTER (WHERE t.status = 'left') > 0
    ORDER BY day DESC, left_queue DESC, s.name
""")


def left_by_service():
    return db.session.execute(LEFT_BY_SERVICE).mappings().all()


# --- Part 5: call next, safe against two staff pressing it at once ----------

def call_next(service_id):
    """Call the next waiting ticket for a service (priority lane first).

    FOR UPDATE SKIP LOCKED means two staff members can never get the same one.
    """
    stmt = (db.select(Ticket)
            .filter_by(service_id=service_id, status="waiting")
            .order_by(Ticket.is_priority.desc(), Ticket.created_at, Ticket.id)
            .limit(1)
            .with_for_update(skip_locked=True))
    t = db.session.scalars(stmt).first()
    if t is None:
        return None
    t.status = "called"
    t.called_at = db.func.now()
    db.session.commit()
    return t
