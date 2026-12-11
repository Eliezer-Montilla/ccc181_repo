\echo '=== A. The waiting line for one service (dashboard / API list) ==='
EXPLAIN ANALYZE
SELECT id FROM tickets
WHERE service_id = 2 AND status = 'waiting'
ORDER BY is_priority DESC, created_at, id;

\echo '=== B. Call next: the first waiting ticket for one service ==='
EXPLAIN ANALYZE
SELECT id FROM tickets
WHERE service_id = 2 AND status = 'waiting'
ORDER BY is_priority DESC, created_at, id
LIMIT 1;

\echo '=== C. All tickets of one person (joins on the foreign key user_id) ==='
EXPLAIN ANALYZE
SELECT id, status, created_at FROM tickets WHERE user_id = 1234;

\echo '=== D. Tickets created in the last day (reports) ==='
EXPLAIN ANALYZE
SELECT count(*) FROM tickets WHERE created_at >= now() - INTERVAL '1 day';
