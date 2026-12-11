# CareLine Week 6 report: queries, reports and REST API

## Title details

| | |
| --- | --- |
| App | CareLine |
| Setting | Clinic laboratory queue (urinalysis, blood test, vaccinations) |
| Name | Eliezer L. Montilla |
| Student ID | 2024-1265 |
| Section | CS3B |
| Date | 11 December 2026 |
| Pull request | TODO: https://github.com/Eliezer-Montilla/ccc181_repo/pull/11 |

## Plan

CareLine needs to answer two questions correctly even when ten people tap at once: the patient asks "what number am I?", and the staff member asks "who is next?". The full plan, with every question and endpoint tied to a requirement ID, is in [plan.md](plan.md) (issue #11). The endpoint reference is in [api.md](../api.md).

## Queries

All queries are in `queries.py` (`text()` with named parameters, no f-strings). The SQL of each one is in [queries.md](queries.md).

| Query | Requirement | Screenshot |
| --- | --- | --- |
| Dashboard join of tickets, users and services, with the subquery that flags "Waiting long" | FR-03, FR-05 | ![Staff dashboard](screenshots/dashboard.png) |
| Window function (ROW_NUMBER and COUNT OVER, priority first) for "You are number 2 of 3" | FR-02, FR-05 | ![My place](screenshots/my-place.png) |
| Daily summary: GROUP BY, FILTER and a CTE | FR-10 | ![Reports](screenshots/reports.png) |
| Today by service: LEFT JOIN, condition in ON | FR-08, FR-10 | (same Reports screenshot) |
| Rowena's report: who leaves before being served (GROUP BY, FILTER, HAVING) | FR-10 | (same Reports screenshot) |

## Correctness

Expected by hand versus what the Reports page showed, on five tickets I created through the web app (details in [queries.md](queries.md)):

| Query | Expected (by hand) | Actual | Match? |
| --- | --- | --- | --- |
| Daily summary, today | joined 5, served 2, no-show 0, left 1, 40.0% | 5, 2, 0, 1, 40.0% | Yes |
| Today by service | Urinalysis 3, Blood test 2, Vaccinations 0 | 3, 2, 0 | Yes |
| Rowena's report, today | Urinalysis: joined 3, left 1, 33.3% | Urinalysis 3, 1, 33.3% | Yes |
| First Call next, Urinalysis | Test B (priority) before Test A | Test B was called first | Yes |

## Concurrency

I ran the two-terminal test in `psql` against my own Docker database. With plain `FOR UPDATE`, the second terminal waited until the first one committed and then returned the same ticket (42). With `FOR UPDATE SKIP LOCKED`, the second terminal did not wait and returned the next ticket (43). `call_next()` uses `SKIP LOCKED`, and the web page and the API share it.

The race in my own setting is two joins for the same service at the same moment. It is prevented by the partial unique index `unique_active_ticket_per_service`, which the database enforces. Full write-up and output: [concurrency.md](concurrency.md).

## Performance

I loaded about 196,000 tickets into my development database and measured four queries with `EXPLAIN ANALYZE`, before and after the index migration (second run of each, warm cache):

| Query | Before | After |
| --- | --- | --- |
| Waiting line for one service | 1.661 ms | 0.328 ms |
| Call next (first waiting ticket) | 0.809 ms | 0.018 ms |
| One person's tickets | 8.657 ms (Seq Scan) | 0.223 ms (index scan) |
| Tickets from the last day | 20.668 ms (Parallel Seq Scan) | 1.819 ms (Index Only Scan) |

The handout's waiting-line query did not show a Seq Scan before the new indexes, because Week 4's partial unique index already covered it. The new indexes still removed its sort step. Plans and explanation: [performance.md](performance.md).

## API

Endpoint table and examples for every endpoint: [api.md](../api.md).

A success and an error response from Postman:

![201 Created](screenshots/api-201.png)

![409 Conflict](screenshots/api-409.png)

## Tests

The Postman collection has 32 requests, with a success and a failure request for every endpoint. In the Collection Runner on my machine, all 84 tests passed and none failed. Collection: [careline.postman_collection.json](careline.postman_collection.json).

![Collection Runner](screenshots/runner.png)

## Reflection

Honestly, everything felt hard this week, even with AI helping. Part of that was my own doing, because I procrastinated. But the many days without classes, because of events, holidays and the like, also made it hard to feel like a student. I also don't like blended learning, and I will always prefer face-to-face classes.

Before the Flutter app uses this API, I would think about how it gets position updates. Right now the app would have to poll `GET /api/v1/tickets/{id}` again and again to see a patient's position change, which means many repeated requests even when nothing has changed.

## Declaration

I used Claude (an AI assistant by Anthropic) to help build this activity. It wrote the first versions of `queries.py`, `api.py`, the Reports page, the index migration, the Postman collection and the documentation drafts. I applied them to my repository, ran them on my own machine, and did the hand-check of the Reports page, the two-terminal concurrency test, the `EXPLAIN ANALYZE` measurements and the Postman run myself, using my own Docker database. The handout's code was the starting point. I reviewed the code and documents and tested them.