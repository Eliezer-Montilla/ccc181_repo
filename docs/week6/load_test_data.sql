-- Practice data for Part 6. DEVELOPMENT DATABASE ONLY. Reset it afterwards (see performance.md).
--
-- Why this differs from the handout: CareLine has a partial UNIQUE index,
-- unique_active_ticket_per_service, so one person can have only ONE waiting or
-- called ticket per service. The handout's script gives ~20,000 random waiting
-- tickets to 50 users, which would break that rule. So we (1) create 5,000 test
-- users, (2) create finished tickets (served / no-show / left) at random, which
-- the rule does not limit, and (3) give each waiting ticket its own distinct
-- (user, service) pair.

INSERT INTO users (name, email)
SELECT 'Test ' || n, 'test' || n || '@example.com'
FROM generate_series(1, 5000) AS n
ON CONFLICT (email) DO NOTHING;

-- 190,000 finished tickets over 90 days (called_at set, so average wait works)
INSERT INTO tickets (user_id, service_id, status, is_priority, created_at, called_at)
SELECT u.ids[1 + floor(random() * array_length(u.ids, 1))::int],
       s.ids[1 + floor(random() * array_length(s.ids, 1))::int],
       (ARRAY['served','served','served','served','served','served','no-show','left','left'])
           [1 + floor(random() * 9)::int],
       random() < 0.1,
       g.created_at,
       g.created_at + random() * INTERVAL '45 minutes'
FROM (SELECT now() - random() * INTERVAL '90 days' AS created_at
      FROM generate_series(1, 190000)) AS g,
     (SELECT array_agg(id) AS ids FROM users) AS u,
     (SELECT array_agg(id) AS ids FROM services) AS s;

-- 6,000 waiting tickets, each with a different (user, service) pair, from today
INSERT INTO tickets (user_id, service_id, status, is_priority, created_at)
SELECT u.id, s.id, 'waiting', random() < 0.1,
       now() - random() * INTERVAL '8 hours'
FROM users u CROSS JOIN services s
WHERE u.email LIKE 'test%@example.com'
  AND NOT EXISTS (SELECT 1 FROM tickets t
                  WHERE t.user_id = u.id AND t.service_id = s.id
                    AND t.status IN ('waiting', 'called'))
ORDER BY random()
LIMIT 6000;

ANALYZE tickets;
