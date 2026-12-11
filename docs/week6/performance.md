# Week 6 performance: indexes and EXPLAIN ANALYZE

## Data used

PostgreSQL 17 in Docker (`careline-db`), development database only. `docs/week6/load_test_data.sql` added 5,000 test users and about 196,000 tickets over 90 days: 190,000 finished tickets (served, no-show or left) and 6,000 waiting tickets. I ran `ANALYZE tickets` afterwards. Each measurement was run twice, and the second run (warm cache) is the one shown.

**Why the script differs from the handout.** CareLine has the partial unique index `unique_active_ticket_per_service`: one person can have only one waiting or called ticket per service. The handout's script (50 users, about 20,000 random waiting tickets) would break it. The script here creates 5,000 users, finished tickets at random, and gives every waiting ticket its own (user, service) pair.

The three indexes come from the migration `a1c4e7b92d10_add_ticket_indexes.py`. I measured "before" after `flask --app app db downgrade` (which drops them) and "after" after `flask --app app db upgrade` and `ANALYZE tickets`, so the only difference between the runs is the three indexes.

| Index | For which query | Why this shape |
| --- | --- | --- |
| `ix_tickets_user_id` | Joining tickets to users, and one person's history | Foreign keys are not indexed automatically |
| `ix_tickets_waiting` on `(service_id, is_priority DESC, created_at, id) WHERE status = 'waiting'` | The waiting line per service, Call next, position in line | **Partial** (waiting rows only, so it stays small) and **composite** (equality column first, then exactly the sort CareLine uses: priority lane first) |
| `ix_tickets_created_at` | The reports that look at a date range | Range on a date |

## The handout's query (A) did not show a Seq Scan, and why

I expected `Seq Scan on tickets` before the index, as the handout says. It did not appear. Week 4's `unique_active_ticket_per_service` is **partial** (only waiting and called rows) and starts with `service_id`, so PostgreSQL used it for `service_id = 2` instead of reading the whole table. The new `ix_tickets_waiting` still helps, because it also stores the rows in queue order: the `Sort` step in the before plan is gone in the after plan.

So I also measured the other queries CareLine runs, where the new indexes matter more.

## Summary

| Query | Before | After | What changed in the plan |
| --- | --- | --- | --- |
| A. Waiting line for one service (about 2,000 rows) | 1.661 ms | 0.328 ms | Bitmap Index Scan on the old partial unique index plus a Sort, then an **Index Only Scan** on `ix_tickets_waiting` with no Sort |
| B. **Call next**: first waiting ticket (`LIMIT 1`) | 0.809 ms | **0.018 ms** | Bitmap scan plus a top-N sort of about 2,000 rows, then an **Index Only Scan** that reads one entry already in queue order |
| C. One person's tickets (`user_id`) | 8.657 ms | **0.223 ms** | **Seq Scan** that threw away 195,970 rows, then a Bitmap Index Scan on `ix_tickets_user_id` |
| D. Tickets from the last day (reports) | 20.668 ms | **1.819 ms** | **Parallel Seq Scan**, then an Index Only Scan on `ix_tickets_created_at` |

Roughly: A is 5 times faster, B about 45 times, C about 39 times and D about 11 times.

## What I learned

- An index helps most when it lets PostgreSQL **skip** work. In B, `ix_tickets_waiting` already stores the rows in the order CareLine calls them (priority lane first, then oldest), so `LIMIT 1` reads one index entry and stops. The time no longer depends on how many people are waiting. That is the Call next button staff press all day.
- C and D were full table scans before. The foreign key `user_id` and the date column `created_at` needed their own indexes, because PostgreSQL does not index foreign keys automatically.
- An index is not always the missing piece: in A an existing partial index was already doing most of the work, which is why I measured instead of guessing.
- Indexes cost disk space and slow every `INSERT` and `UPDATE` a little, so I added three for queries CareLine really runs, not one per column.

## Full output, before the indexes

```
=== A. The waiting line for one service (dashboard / API list) ===
 Sort  (cost=1983.50..1988.52 rows=2009 width=13) (actual time=1.454..1.526 rows=1992 loops=1)
   Sort Key: is_priority DESC, created_at, id
   Sort Method: quicksort  Memory: 111kB
   ->  Bitmap Heap Scan on tickets  (cost=129.52..1873.28 rows=2009 width=13) (actual time=0.241..0.637 rows=1992 loops=1)
         Recheck Cond: ((service_id = 2) AND ((status)::text = ANY ('{waiting,called}'::text[])))
         Filter: ((status)::text = 'waiting'::text)
         Heap Blocks: exact=46
         ->  Bitmap Index Scan on unique_active_ticket_per_service  (cost=0.00..129.02 rows=2009 width=0) (actual time=0.230..0.230 rows=1992 loops=1)
               Index Cond: (service_id = 2)
 Planning Time: 0.747 ms
 Execution Time: 1.661 ms

=== B. Call next: the first waiting ticket for one service ===
 Limit  (cost=1883.33..1883.33 rows=1 width=13) (actual time=0.791..0.792 rows=1 loops=1)
   ->  Sort  (cost=1883.33..1888.35 rows=2009 width=13) (actual time=0.790..0.790 rows=1 loops=1)
         Sort Key: is_priority DESC, created_at, id
         Sort Method: top-N heapsort  Memory: 25kB
         ->  Bitmap Heap Scan on tickets  (cost=129.52..1873.28 rows=2009 width=13) (actual time=0.205..0.553 rows=1992 loops=1)
               Recheck Cond: ((service_id = 2) AND ((status)::text = ANY ('{waiting,called}'::text[])))
               Filter: ((status)::text = 'waiting'::text)
               Heap Blocks: exact=46
               ->  Bitmap Index Scan on unique_active_ticket_per_service  (cost=0.00..129.02 rows=2009 width=0) (actual time=0.195..0.196 rows=1992 loops=1)
                     Index Cond: (service_id = 2)
 Planning Time: 0.089 ms
 Execution Time: 0.809 ms

=== C. All tickets of one person (joins on the foreign key user_id) ===
 Seq Scan on tickets  (cost=0.00..4078.09 rows=39 width=18) (actual time=0.176..8.644 rows=37 loops=1)
   Filter: (user_id = 1234)
   Rows Removed by Filter: 195970
 Planning Time: 0.037 ms
 Execution Time: 8.657 ms

=== D. Tickets created in the last day (reports) ===
 Finalize Aggregate  (cost=4657.73..4657.74 rows=1 width=8) (actual time=18.371..20.638 rows=1 loops=1)
   ->  Gather  (cost=4657.62..4657.73 rows=1 width=8) (actual time=18.177..20.628 rows=2 loops=1)
         Workers Planned: 1
         Workers Launched: 1
         ->  Partial Aggregate  (cost=3657.62..3657.63 rows=1 width=8) (actual time=15.982..15.983 rows=1 loops=2)
               ->  Parallel Seq Scan on tickets  (cost=0.00..3645.72 rows=4759 width=0) (actual time=0.013..15.612 rows=4074 loops=2)
                     Filter: (created_at >= (now() - '1 day'::interval))
                     Rows Removed by Filter: 93930
 Planning Time: 0.088 ms
 Execution Time: 20.668 ms
```

## Full output, after the indexes

```
=== A. The waiting line for one service (dashboard / API list) ===
 Index Only Scan using ix_tickets_waiting on tickets  (cost=0.28..82.83 rows=1974 width=13) (actual time=0.018..0.254 rows=1992 loops=1)
   Index Cond: (service_id = 2)
   Heap Fetches: 2
 Planning Time: 0.579 ms
 Execution Time: 0.328 ms

=== B. Call next: the first waiting ticket for one service ===
 Limit  (cost=0.28..0.32 rows=1 width=13) (actual time=0.008..0.009 rows=1 loops=1)
   ->  Index Only Scan using ix_tickets_waiting on tickets  (cost=0.28..82.83 rows=1974 width=13) (actual time=0.008..0.008 rows=1 loops=1)
         Index Cond: (service_id = 2)
         Heap Fetches: 0
 Planning Time: 0.088 ms
 Execution Time: 0.018 ms

=== C. All tickets of one person (joins on the foreign key user_id) ===
 Bitmap Heap Scan on tickets  (cost=4.60..142.98 rows=39 width=18) (actual time=0.044..0.202 rows=37 loops=1)
   Recheck Cond: (user_id = 1234)
   Heap Blocks: exact=35
   ->  Bitmap Index Scan on ix_tickets_user_id  (cost=0.00..4.59 rows=39 width=0) (actual time=0.023..0.023 rows=37 loops=1)
         Index Cond: (user_id = 1234)
 Planning Time: 0.056 ms
 Execution Time: 0.223 ms

=== D. Tickets created in the last day (reports) ===
 Aggregate  (cost=252.12..252.13 rows=1 width=8) (actual time=1.786..1.787 rows=1 loops=1)
   ->  Index Only Scan using ix_tickets_created_at on tickets  (cost=0.42..232.16 rows=7985 width=0) (actual time=0.101..1.339 rows=8146 loops=1)
         Index Cond: (created_at >= (now() - '1 day'::interval))
         Heap Fetches: 8
 Planning Time: 0.097 ms
 Execution Time: 1.819 ms
```

The raw files are `docs/week6/explain_before.txt` and `docs/week6/explain_after.txt`.

## Reset

The 196,000 practice tickets were only for measuring. I rebuilt the development database from the migrations, which also shows they work from an empty database:

```
docker compose down -v
docker compose up -d
flask --app app db upgrade
flask --app app seed
```