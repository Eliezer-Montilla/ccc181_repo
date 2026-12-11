# Week 6 concurrency: call next

## The race

Week 4's Call next read the oldest waiting ticket and then updated it. If two staff members both read before either one wrote, both called the same patient and the next patient was skipped (NFR-03 is about this kind of problem).

## Two-terminal test

Two `psql` sessions (`docker exec -it careline-db psql -U careline -d careline`) against my own Docker database, with Urinalysis (service 1) having several tickets waiting. Terminal 1 opened a transaction and selected the next waiting ticket. Terminal 2 then ran the same query while Terminal 1 still held its lock.

### Plain `FOR UPDATE`: terminal 2 waits

```
[T1] BEGIN;
[T1] SELECT id FROM tickets WHERE service_id = 1 AND status = 'waiting'
     ORDER BY is_priority DESC, created_at, id LIMIT 1 FOR UPDATE;
[T1]  id = 42                    <- terminal 1 holds the lock
[T2] BEGIN;
[T2] SELECT ... FOR UPDATE;      <- no answer: it is WAITING for the lock
[T1] COMMIT;                     <- lock released
[T2]  id = 42                    <- terminal 2 finally answers, with the SAME ticket
[T2] COMMIT;
```

Locking alone makes the second staff member wait. In a real Call next, terminal 1 would set ticket 42 to `called` before committing, so terminal 2 would find that it no longer matches `status = 'waiting'` and get no ticket, even though other patients are waiting. Either way the second staff member is stuck.

### `FOR UPDATE SKIP LOCKED`: terminal 2 skips

```
[T1] BEGIN;
[T1] SELECT ... LIMIT 1 FOR UPDATE SKIP LOCKED;   -> id = 42  (lock held)
[T2] BEGIN;
[T2] SELECT ... LIMIT 1 FOR UPDATE SKIP LOCKED;   -> id = 43  (did not wait)
[T1] COMMIT;
[T2] COMMIT;
```

Terminal 2 did not wait. It skipped the ticket terminal 1 had locked and returned the next one. That is what two staff members pressing Call next at the same moment need.

## How the app uses it

`call_next()` in `queries.py` selects the next waiting ticket for one service, priority lane first, with `with_for_update(skip_locked=True)`, sets it to `called` and commits. The staff web page and the API endpoint `POST /api/v1/services/{id}/call-next` both call this one function, so they behave the same way.

## The same kind of race in CareLine's own setting

**Two patients (or one patient tapping twice) joining the same service at the same moment.** If the app only checked "does this person already have an active ticket?" and then inserted, both requests could pass the check and the patient would get two tickets, so people would be called twice.

What prevents it:

- **A UNIQUE constraint**, not a row lock: the partial unique index `unique_active_ticket_per_service` on `(user_id, service_id) WHERE status IN ('waiting', 'called')` is enforced by the database, so the second insert fails even when both requests run at the exact same time. A lock cannot help here because there is no existing row to lock yet.
- The web page catches the `IntegrityError` and shows a friendly message; the API turns it into **409** ("You already have an active ticket for this service").
- Ticket numbers (NFR-03) are made by an identity column, which PostgreSQL hands out atomically, so two patients never get the same number.