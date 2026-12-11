# Week 6 queries: what I ran and what I checked

All SQL lives in `queries.py`, written with `text()` and named parameters (no f-strings).

## Part 2: the dashboard join

```sql
SELECT t.id, t.service_id, u.name AS person, s.name AS service,
       t.status, t.is_priority, t.created_at,
       t.created_at < now() - (
           SELECT AVG(called_at - created_at) FROM tickets WHERE called_at IS NOT NULL
       ) AS waiting_long
FROM tickets t
JOIN users u    ON u.id = t.user_id
JOIN services s ON s.id = t.service_id
WHERE t.status IN ('waiting', 'called')
  AND (CAST(:service_id AS integer) IS NULL OR t.service_id = :service_id)
ORDER BY t.is_priority DESC, t.created_at, t.id
```

### SELECT statements for one dashboard load

Measured with `SQLALCHEMY_ECHO=1`, counting one `[generated…]` or `[cached…]` line per statement, with 4 and then 30 tickets waiting.

| Version | Statements at 4 tickets | Statements at 30 tickets | Grows with |
| --- | --- | --- | --- |
| Week 4 code (tag `week4`) | 5: the queue, the services, and one `COUNT` per service (3) | 5 | the number of **services** |
| Week 6 code | **2**: the join, and one query for services with their waiting counts | **2** | nothing |

The Week 4 dashboard only printed ticket numbers, so it never hit the N+1 problem in the handout. The problem shows up as soon as the dashboard shows the patient's name, which the join now allows. I measured the naive ORM version (`t.user.name` and `t.service.name` for each ticket) with 30 tickets: **34 statements** (1 + one per user + one per service). The join does the same job in 1.

### Row-count check

| Check | Result |
| --- | --- |
| `SELECT count(*) FROM tickets WHERE status IN ('waiting', 'called');` | 30 |
| Rows on the dashboard | 30 |
| Per-service badges (11 + 10 + 9) vs `GROUP BY service` in psql | match |

## Part 3: position in line

```sql
WITH line AS (
    SELECT id,
           ROW_NUMBER() OVER (PARTITION BY service_id
                              ORDER BY is_priority DESC, created_at, id) AS position,
           COUNT(*) OVER (PARTITION BY service_id) AS in_line
    FROM tickets
    WHERE status = 'waiting'
)
SELECT position, in_line FROM line WHERE id = :ticket_id
```

The `ORDER BY` has `is_priority DESC` first so the priority lane is ahead of everyone else, as in Week 3.

## Part 4: reports

Daily summary (FILTER and a CTE), today by service (LEFT JOIN, date condition in `ON`), the waiting-long subquery (inside the Part 2 query) and Rowena's report are in `queries.py`: `DAILY_SUMMARY`, `SERVICES_TODAY`, `WAITING_LIST`, `LEFT_BY_SERVICE`.

**Rowena's report (FR-10): who leaves before being served?**

```sql
SELECT (t.created_at AT TIME ZONE 'Asia/Manila')::date AS day,
       s.name AS service,
       COUNT(*) AS joined,
       COUNT(*) FILTER (WHERE t.status = 'left') AS left_queue,
       ROUND(100.0 * COUNT(*) FILTER (WHERE t.status = 'left') / COUNT(*), 1) AS left_pct
FROM tickets t
JOIN services s ON s.id = t.service_id
WHERE t.created_at >= now() - INTERVAL '7 days'
GROUP BY 1, s.name
HAVING COUNT(*) FILTER (WHERE t.status = 'left') > 0
ORDER BY day DESC, left_queue DESC, s.name
```

It uses GROUP BY, FILTER and HAVING (service-days where nobody left are hidden).

### Checked by hand (Part 4e)

Scenario, built through the web app on an empty database on 11 December 2026: 5 tickets today. Test A, Test B (priority lane) and Test C joined Urinalysis. Test D and Test E joined Blood test. I called and served two Urinalysis tickets with Call next, and Test C left the queue from My place. Test D and Test E are still waiting.

| Query | Expected (by hand) | Actual | Match? |
| --- | --- | --- | --- |
| Daily summary, today | joined 5, served 2, no-show 0, left 1, 40.0% | 5, 2, 0, 1, 40.0% | Yes |
| Today by service | Urinalysis 3, Blood test 2, Vaccinations 0 | 3, 2, 0 (Vaccinations still listed, wait shown as a dash) | Yes |
| Rowena's report, today | Urinalysis: joined 3, left 1, 33.3% (Blood test hidden by HAVING) | Urinalysis 3, 1, 33.3% only | Yes |
| First Call next, Urinalysis | Test B (priority) called before Test A | Test B was called first | Yes |

![Reports page after the hand-check](screenshots/reports.png)

> **TODO (yours):** repeat this on **your own** machine with your own five tickets, and replace the "Actual" column with what *your* Reports page shows. The numbers above come from a run on a fresh test database; your reviewer will expect your own evidence and screenshots.
