# Week 6 plan: queries and API

Issue: [#11 Week 6: queries, reports and REST API](https://github.com/Eliezer-Montilla/ccc181_repo/issues/11)

Requirements covered this week: **FR-02, FR-03, FR-04, FR-05, FR-07, FR-08, FR-10, FR-11**, plus NFR-03 (two staff can never call the same patient).

## 1a. The questions CareLine asks

| Question | Who asks | Requirement | Kind of query |
| --- | --- | --- | --- |
| Who is waiting or called, with their name, service and priority? | Staff (Rowena) | FR-03, FR-05 | JOIN of three tables |
| What number am I, out of how many in my line? | Patient (Alex) | FR-02, FR-05 | Window function (`ROW_NUMBER`, `COUNT OVER`) in a CTE |
| How many are waiting for each service, and which services can I call? | Staff (Rowena) | FR-08 | LEFT JOIN with GROUP BY |
| How many patients joined, were served, were no-shows or left each day? | Staff (Rowena) | FR-10 | Aggregate with FILTER, in a CTE |
| Which services had tickets today, including ones with none? | Staff (Rowena) | FR-08, FR-10 | LEFT JOIN with GROUP BY (condition in `ON`) |
| Who has waited longer than average? | Staff (Rowena) | FR-03 | Scalar subquery |
| **Rowena's report:** how many patients left before being served, per service, per day? | Staff (Rowena) | **FR-10** | JOIN, GROUP BY, FILTER and HAVING |
| Who is called next, and what if two staff press Call next together? | Staff (Rowena) | FR-04, NFR-03 | Transaction with `FOR UPDATE SKIP LOCKED` |

## 1b. The API endpoints

Plural nouns, the action in the HTTP method, every path under `/api/v1`.

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| `GET /api/v1/services` | List active services | 200 | | FR-01 |
| `POST /api/v1/services` | Add a service *(my setting's own resource)* | 201 | 400, 409, 422 | FR-07 |
| `GET /api/v1/services/{id}` | One service | 200 | 404 | FR-07 |
| `PATCH /api/v1/services/{id}` | Rename, change minutes, switch on or off | 200 | 400, 404, 409, 422 | FR-07 |
| `GET /api/v1/tickets?status=waiting` | List tickets, filtered and paged, priority lane first | 200 | 400 | FR-03, FR-08 |
| `POST /api/v1/tickets` | Join the queue (optionally in the priority lane) | 201 | 400, 409, 422 | FR-01, FR-05 |
| `GET /api/v1/tickets/{id}` | One ticket with its position | 200 | 404 | FR-02 |
| `PATCH /api/v1/tickets/{id}` | Change status (call, serve, no-show, leave) | 200 | 404, 409, 422 | FR-04, FR-06 |
| `DELETE /api/v1/tickets/{id}` | Remove a mistaken ticket | 204 | 404 | FR-11 |
| `POST /api/v1/services/{id}/call-next` | Call the next waiting ticket for a service | 200 | 404, 409 | FR-04 |

**Design decisions that come from CareLine, not from the handout**

- *Priority lane.* Queue order is `is_priority DESC, created_at, id` in every query and in the API, so a priority patient is always position 1 of their service's line (FR-05).
- *Privacy.* The ticket JSON never contains the patient's name or email, because anyone can read the list endpoint. The staff dashboard (HTML) shows the name.
- *409 for "already in line".* The Week 4 partial unique index `unique_active_ticket_per_service` allows one waiting or called ticket per person per service. The API turns that `IntegrityError` into a clear 409 instead of a 500.
