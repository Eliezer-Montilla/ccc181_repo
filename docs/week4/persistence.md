# CareLine - Week 4 Persistence Test

## 1. Purpose

This document records the database persistence tests for CareLine, a clinic laboratory queue management application.

The purpose is to verify that PostgreSQL preserves ticket records when Docker containers are stopped and recreated, and that the database can be rebuilt from scratch using the committed migrations and seed command.

## 2. Initial Database State

Before restarting Docker, the following SQL query was executed:

```sql
SELECT id, status, service_id, created_at
FROM tickets
ORDER BY id;
```

### Results Before Restart

| Ticket ID | Status | Service ID | Created At |
|---|---|---|---|
| 1 | served | 1 | 2026-12-10 19:54:21.687159+00 |
| 2 | waiting | 2 | 2026-12-10 19:59:34.935817+00 |
| 3 | no-show | 2 | 2026-12-10 20:00:08.952479+00 |
| 4 | left | 1 | 2026-12-10 20:00:57.15719+00 |
| 10 | waiting | 1 | 2026-12-10 20:29:39.965592+00 |
| 11 | waiting | 1 | 2026-12-10 20:51:01.284595+00 |

The database contained six tickets across two services.

The records included served, waiting, no-show, and left statuses.

## 3. Docker Shutdown Procedure

The Flask application was stopped using `Ctrl + C`.

The following command was executed to stop and remove the Docker containers:

```powershell
docker compose down
```

Afterward, the following command was executed:

```powershell
docker compose ps
```

The output showed no running containers:

```text
NAME      IMAGE     COMMAND   SERVICE   CREATED   STATUS    PORTS
```

This confirmed that the Docker containers had stopped.

## 4. Docker Restart Procedure

The database container was recreated using:

```powershell
docker compose up -d
```

Docker successfully created the network and started the PostgreSQL container.

The container status was initially:

```text
careline-db   Up 3 seconds (health: starting)
```

After waiting, the status was checked again:

```powershell
docker compose ps
```

The database reported:

```text
careline-db   postgres:17   ...   db   ...   Up 19 seconds (healthy)
```

This confirmed that PostgreSQL had successfully restarted and was healthy.

## 5. Database Verification After Restart

PostgreSQL was accessed again using:

```powershell
docker compose exec db psql -U careline -d careline
```

The same SQL query was executed:

```sql
SELECT id, status, service_id, created_at
FROM tickets
ORDER BY id;
```

### Results After Restart

| Ticket ID | Status | Service ID | Created At |
|---|---|---|---|
| 1 | served | 1 | 2026-12-10 19:54:21.687159+00 |
| 2 | waiting | 2 | 2026-12-10 19:59:34.935817+00 |
| 3 | no-show | 2 | 2026-12-10 20:00:08.952479+00 |
| 4 | left | 1 | 2026-12-10 20:00:57.15719+00 |
| 10 | waiting | 1 | 2026-12-10 20:29:39.965592+00 |
| 11 | waiting | 1 | 2026-12-10 20:51:01.284595+00 |

## 6. Comparison and Verification

The database records before and after the Docker restart were compared.

| Verification | Result |
|---|---|
| All six ticket IDs remained | Passed |
| Ticket statuses remained unchanged | Passed |
| Service IDs remained unchanged | Passed |
| Creation timestamps remained unchanged | Passed |
| PostgreSQL restarted successfully | Passed |
| Database container became healthy | Passed |

No ticket records were lost or modified during the Docker shutdown and restart.

**Screenshot limitation:** The original before-and-after dashboard and database screenshots were not saved. The comparison results above were verified during the test, but the original visual evidence is unavailable.

## 7. Original Restart Screenshot References

The following screenshots were intended to document the original restart test:

### Before Docker Restart

- `screenshots/before-restart-dashboard.png`
- `screenshots/before-restart-database.png`

### After Docker Restart

- `screenshots/after-restart-dashboard.png`
- `screenshots/after-restart-database.png`

These screenshots were not saved. They are listed here for reference only and are not included as available evidence.

## 8. Rebuild From Scratch

**Status: Passed**

A verified database backup was created before removing the existing Docker volume. The backup was checked using `pg_restore --list` to confirm that it was a valid PostgreSQL archive.

The database was then removed and recreated using the following commands:

```powershell
docker compose down -v
docker compose up -d
flask --app app db upgrade
flask --app app seed
```

The `docker compose down -v` command removed the existing named volume and its database records. A new PostgreSQL container and volume were created afterward.

### Migration Results

The migration command successfully applied both migrations:

- `03d917df3307` – Initial database schema.
- `6e66e19b7783` – Add active column to services.

The database tables were recreated successfully:

- `alembic_version`
- `services`
- `tickets`
- `users`

### Seed Results

The seed command completed successfully:

```text
Services are ready. Added 3 new service(s).
```

The three starting services were verified in PostgreSQL:

| ID | Service Name | Average Minutes | Active |
|---|---|---:|---|
| 1 | Urinalysis | 15 | true |
| 2 | Blood test | 15 | true |
| 3 | Vaccinations | 15 | true |

### Application Verification

After rebuilding the database:

1. The PostgreSQL container became healthy.
2. The CareLine homepage opened successfully.
3. The staff dashboard opened successfully.
4. The patient join form displayed the available services.
5. A new test ticket was successfully created.

The ticket was verified using:

```sql
SELECT id, user_id, service_id, status, created_at
FROM tickets
ORDER BY id;
```

The first verification returned one newly created ticket:

| Ticket ID | User ID | Service ID | Status |
|---|---|---|---|
| 1 | 1 | 1 | waiting |

A later check showed two waiting tickets:

| Ticket ID | Status | Service ID |
|---|---|---|
| 1 | waiting | 1 |
| 2 | waiting | 1 |

This confirms that the application can operate using a newly rebuilt database and that the migration and seed commands work successfully.

### Rebuild Screenshots

The following screenshots were saved in `docs/week4/screenshots/`:

- `screenshots/rebuild-database.png` – SQL query showing the database after rebuilding.
- `screenshots/rebuild-services.png` – Available services after seeding.
- `screenshots/rebuild-ticket.png` – Successful ticket creation.

## 9. Additional Evidence After Rebuild

The following screenshots document the current application and database state after the successful rebuild-from-scratch test:

- `screenshots/current-staff-dashboard.png` – Current staff dashboard showing two waiting tickets.
- `screenshots/current-database.png` – PostgreSQL query showing the two current ticket records.

These screenshots document the current state only. They are not presented as evidence of the original six-ticket restart comparison.

## 10. Conclusion

The Docker shutdown-and-restart persistence test was executed successfully. The six existing tickets were verified to retain their original IDs, statuses, service IDs, and creation timestamps after the PostgreSQL container was stopped and recreated. However, the original screenshots documenting that comparison were not saved.

The rebuild-from-scratch test also passed. The database was successfully recreated using the committed migrations and seed command. The CareLine application opened, displayed the available services, and accepted new tickets.

These tests demonstrate that the PostgreSQL named volume preserves data across normal Docker restarts and that the database can be recreated from scratch using the project's migration and seed setup.