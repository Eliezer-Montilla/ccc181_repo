# Schema self-review

**Works well:** `is_priority` is on `tickets`, not on `users`. A patient may use the priority lane on one visit and not the next, so the flag belongs to the visit. (Found with question 1, coverage: FR-01 and FR-05 are both covered.)

**Problem:** Nothing stops a patient from getting two active tickets for the same service. A double tap on Join, or a second tab, could create two waiting tickets for the same person, so they would take two places in line and the "people ahead" count would be wrong for others. (Found with question 4, bad data.)
**Change:** I added a rule to the schema: a patient can have only one ticket per service with status `waiting` or `called`. In PostgreSQL this is a partial unique index on `tickets (user_id, service_id)` where status is `waiting` or `called`. A patient can still join a different service, or join the same service again after being served or leaving.

**Problem:** `tickets.called_at` is not used by any requirement. FR-04 only needs the status to change. (Found with question 1, coverage.)
**Change:** I kept it. It records when a ticket was called, and Week 5 reports such as the waiting time per service need it. I will add that report as a requirement when I write the Week 5 queries.