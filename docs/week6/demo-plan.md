# CareLine demo plan (7 minutes)

For **Wednesday, December 16** add 2 to 3 minutes for the Flutter app, and fix anything from the December 2 feedback.

| Time | Part | What I will show |
| --- | --- | --- |
| 1 min | **Problem** | A clinic laboratory on weekday mornings. Alex (patient) is afraid to step away because he cannot tell when his turn comes; Rowena (lab staff) runs the line and needs to call people fairly. MVP: join, see my place, staff call and serve, priority lane first, nothing lost on restart. |
| 2 min | **User flow** | On a phone-width window: join as Alex in the **Blood test** line, then join a second person ticking the **priority lane**, and show My place ("You are number 2 of 2", then "You're next!"). Switch to the staff dashboard: patient names, priority badge, **Waiting long** badge, press **Call next: Blood test**, then Serve. Show My place update within 10 seconds. |
| 1 min | **Data** | The ERD (`docs/week4/erd.png`), a ticket row in psql (`SELECT * FROM tickets ORDER BY id DESC LIMIT 3;`), and the Reports page: daily summary, today by service (Vaccinations with 0), and "left before being served" (Rowena's report). |
| 2 min | **API** | Run the Postman collection (32 requests, every test green), then send one request that must fail: `PATCH /api/v1/tickets/{id}` with `{"status": "called"}` on a ticket that is already served, which returns **409**. |
| 1 min | **Code** | `call_next()` in `queries.py`: the `FOR UPDATE SKIP LOCKED` query, in my own words. |

## Failure plan

- Before my turn: `docker compose up -d`, `flask --app app db upgrade`, `flask --app app seed`, start Flask, open Postman, and create a few tickets so the dashboard and Reports are not empty.
- Keep screenshots of the join page, My place, dashboard, Reports page, and the Postman Collection Runner open in a folder in case the network or Docker fails (the app loads Bootstrap from a CDN, so without internet it looks unstyled).
- Have `docs/api.md` open as a fallback to show the endpoints.

## Questions I expect, and my answers (practise aloud)

- **Why these tables and keys?** `users`, `services` and `tickets`: a patient can have many tickets and a service has many tickets, so `tickets` holds two foreign keys. Email is UNIQUE so the same person is one user. Primary keys are identity columns so two patients never get the same number.
- **What happens on delete?** The foreign keys are `ON DELETE RESTRICT`: you cannot delete a user or service that has tickets, which protects history. A service with tickets is switched off (`active = false`) instead of deleted. Deleting a mistaken *ticket* is allowed (FR-11), after a confirmation.
- **Walk me through this join.** The dashboard joins `tickets` to `users` and `services` on their foreign keys so one query returns the number, patient name, service and status. It is ordered priority first, then oldest first, then id. This replaced a query per row (N+1); I measured 34 statements with the naive ORM version and 1 with the join.
- **Where is your index used?** `ix_tickets_waiting` is a partial, composite index in exactly the queue order. Call next reads one entry from it (`EXPLAIN ANALYZE`: 0.73 ms to 0.025 ms). The foreign key index and the date index fix two full table scans.
- **What if two users do this at the same moment?** Two staff pressing Call next: `FOR UPDATE SKIP LOCKED`, so the second one skips the locked row and gets the next patient (tested with 14 simultaneous requests: 10 different tickets, no duplicates). One patient joining twice: the partial unique index `unique_active_ticket_per_service` makes the second insert fail, and the app shows a message (409 in the API).
- **Why this status code?** 201 + `Location` for a new ticket; 400 when the body cannot be read; 422 when the JSON is valid but a value is wrong; 404 for a missing ticket; **409** when the request is valid but contradicts the ticket's state (serve a ticket that already left, or join twice).
- **Why PATCH and not PUT?** The client sends only the field that changes (the status), not the whole ticket. PUT would replace the entire resource.
- **What stops bad data if someone skips your form?** The API validates every field on the server (type, length, an active service) and returns field-level 422 errors; the status rules are a small state machine on the server; and PostgreSQL itself has CHECK, UNIQUE and FOREIGN KEY constraints.
- **Show the issue, branch and pull request.** `feature/week6-api`, the issue `Week 6: queries, reports and REST API`, and the merged pull request (add the link here).
