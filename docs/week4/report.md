# CareLine: Week 4 Database Report

## 1. Title Details

- **Application:** CareLine
- **Setting:** Clinic laboratory (urinalysis, blood test, and vaccinations)
- **Student:** Eliezer Montilla
- **Student ID:** 2024-1265
- **Section:** CS3B
- **Date:** December 11, 2026
- **GitHub Repository:** https://github.com/Eliezer-Montilla/ccc181_repo
- **GitHub Issue:** https://github.com/Eliezer-Montilla/ccc181_repo/issues/7
- **Merged Pull Request:** https://github.com/Eliezer-Montilla/ccc181_repo/pull/9
- **MOLE Submission:** https://online.msuiit.edu.ph/moodle/mod/assign/view.php?id=189679

## 2. Requirements and Feedback

### 2.1 Requirements Summary

CareLine is a clinic laboratory queue management application. Its purpose is to help patients know their queue status and help laboratory staff manage waiting patients.

The requirements document contains:

- **11 functional requirements (FR-01 to FR-11).**
- **6 non-functional requirements (NFR-01 to NFR-06).**

The functional requirements cover joining the queue, viewing ticket information, managing the queue, priority handling, leaving the queue, managing services, and deleting mistaken tickets.

The non-functional requirements cover performance, reliability, data integrity, accessibility, usability, and security.

The MVP consists of FR-01 to FR-07 and NFR-01 to NFR-04 and NFR-06.

The following features remain outside the semester's scope:

- SMS or push notifications when a ticket is called.
- Staff login and role management.

Full requirements: [requirements.md](../requirements.md)

### 2.2 Feedback from a Real Person

The requirements were checked with a graduating BS Computer Science student who is not enrolled in CCC181.

The person reported:

- Nothing was missing.
- Nothing was incorrect or unimportant.
- The three most important qualities were clarity, consistency, and visual design.

No changes were made to the requirements list.

However, the person consulted was not a clinic patient or staff member. Therefore, this feedback is a limited validation of the requirements and does not replace feedback from someone working in or receiving services from an actual clinic.

## 3. Entity Relationship Diagram

The database contains three main entities:

- **Users:** Stores patient information.
- **Services:** Stores the available clinic laboratory services.
- **Tickets:** Stores each patient's queue transaction.

![CareLine ERD](erd.png)

### Relationships

1. One user can have many tickets. This is a one-to-many relationship between `users` and `tickets`.
2. One service can have many tickets. This is a one-to-many relationship between `services` and `tickets`.
3. Each ticket belongs to exactly one user and one service.

The foreign keys are stored in the `tickets` table:

- `tickets.user_id` references `users.id`.
- `tickets.service_id` references `services.id`.

Both relationships use `ON DELETE RESTRICT`. This prevents deleting a user or service that is referenced by existing tickets.

Full database design: [schema.md](schema.md)

## 4. PostgreSQL Schema and Constraints

The database uses PostgreSQL with three main application tables.

### 4.1 Users Table

The `users` table stores patient information.

| Column | Type | Constraint |
|---|---|---|
| id | integer | Primary key, generated identity |
| name | varchar(60) | NOT NULL |
| email | varchar(120) | NOT NULL, UNIQUE |

The email constraint prevents duplicate patient email addresses.

Actual PostgreSQL constraints:

```text
"users_pkey" PRIMARY KEY, btree (id)
"users_email_key" UNIQUE CONSTRAINT, btree (email)
```

The table is referenced by `tickets.user_id`, with `ON DELETE RESTRICT`.

### 4.2 Services Table

The `services` table stores available clinic services.

| Column | Type | Constraint |
|---|---|---|
| id | integer | Primary key, generated identity |
| name | varchar(60) | NOT NULL, UNIQUE |
| avg_minutes | integer | NOT NULL, DEFAULT 15 |
| active | boolean | NOT NULL, DEFAULT true |

The `avg_minutes` column must be greater than zero.

Actual PostgreSQL constraints:

```text
"services_pkey" PRIMARY KEY, btree (id)
"services_name_key" UNIQUE CONSTRAINT, btree (name)
"services_avg_minutes_check" CHECK (avg_minutes > 0)
```

The `active` column allows services to be switched off without requiring the service record to be removed.

### 4.3 Tickets Table

The `tickets` table stores queue transactions.

| Column | Type | Constraint |
|---|---|---|
| id | integer | Primary key, generated identity |
| user_id | integer | NOT NULL, foreign key |
| service_id | integer | NOT NULL, foreign key |
| status | varchar(20) | NOT NULL, DEFAULT 'waiting', CHECK |
| is_priority | boolean | NOT NULL, DEFAULT false |
| created_at | timestamptz | NOT NULL, DEFAULT now() |
| called_at | timestamptz | Nullable |

Allowed ticket statuses are:

- `waiting`
- `called`
- `served`
- `no-show`
- `left`

Actual PostgreSQL constraints and indexes:

```text
"tickets_pkey" PRIMARY KEY, btree (id)

"unique_active_ticket_per_service" UNIQUE,
btree (user_id, service_id)
WHERE status IN ('waiting', 'called')

"tickets_status_check" CHECK (
    status IN ('waiting', 'called', 'served', 'no-show', 'left')
)

"tickets_service_id_fkey"
FOREIGN KEY (service_id)
REFERENCES services(id)
ON DELETE RESTRICT

"tickets_user_id_fkey"
FOREIGN KEY (user_id)
REFERENCES users(id)
ON DELETE RESTRICT
```

### 4.4 Database Design Decisions

The primary keys use generated identity values so PostgreSQL generates unique IDs.

The foreign keys ensure that every ticket belongs to an existing patient and service.

The partial unique index prevents one patient from having two active tickets for the same service. A patient can still join another service or join the same service again after their previous ticket is no longer active.

The database uses timestamps with time zones to record when tickets were created and called.

The queue position and number of waiting patients are calculated from ticket records rather than stored separately.

The actual database descriptions were obtained using:

```sql
\d users
\d services
\d tickets
```

## 5. Three Important Design Decisions

### Decision 1: Store Priority on Tickets

The `is_priority` column belongs to `tickets`, not `users`.

A patient may qualify for or use the priority lane on one visit but not necessarily on another. Therefore, priority is a property of an individual queue transaction.

This supports FR-01 and FR-05.

### Decision 2: Prevent Duplicate Active Tickets

The database uses a partial unique index on `(user_id, service_id)` for tickets whose status is `waiting` or `called`.

This prevents duplicate active tickets for the same patient and service, including situations where a patient accidentally submits the join form more than once.

This protects queue accuracy and supports NFR-03.

### Decision 3: Keep the called_at Timestamp

The `called_at` column records when staff call a ticket.

Although the current requirements do not directly require a waiting-time report, keeping this timestamp supports possible future reports, such as calculating how long patients wait for each service.

## 6. Schema Self-Review

The database schema was reviewed for missing requirements and possible data problems.

### What Works Well

The priority flag is stored in the `tickets` table because priority can differ between patient visits.

This correctly represents the requirements for joining the queue and priority-lane handling.

### Problem 1: Duplicate Active Tickets

The original design did not prevent a patient from creating two active tickets for the same service.

This could happen through repeated clicks or opening multiple tabs.

**Change made:** Added the partial unique index:

```sql
CREATE UNIQUE INDEX unique_active_ticket_per_service
ON tickets (user_id, service_id)
WHERE status IN ('waiting', 'called');
```

### Problem 2: Unused called_at Column

The `called_at` column is not directly required by the current functional requirements.

**Decision:** Kept the column because it can support future waiting-time reports.

Full self-review: [schema-review.md](schema-review.md)

## 7. Database Migrations and Seeding

Flask-Migrate and Alembic were used to manage database schema changes.

### Migration 1: Initial Database Schema

File: `03d917df3307_initial_database_schema.py`

This migration created the initial database structure, including:

- `users`
- `services`
- `tickets`

It established the primary keys, foreign keys, unique constraints, status check constraint, and partial unique index.

### Migration 2: Add Active Column to Services

File: `6e66e19b7783_add_active_column_to_services.py`

This migration added the `active` column to the `services` table.

The column allows staff to deactivate services without removing their records.

### Applying Migrations

The migrations were applied using:

```powershell
flask --app app db upgrade
```

The database was also checked using:

```powershell
flask --app app db check
```

The result was:

```text
No new upgrade operations detected.
```

### Seeding

The seed command was executed using:

```powershell
flask --app app seed
```

The initial seed after rebuilding added three services:

```text
Services are ready. Added 3 new service(s).
```

The seed command was also tested again. It reported:

```text
Services are ready. Added 0 new service(s).
```

This confirms that running the seed command again does not create duplicate services.

The starting services are:

| ID | Service | Average Minutes | Active |
|---|---|---:|---|
| 1 | Urinalysis | 15 | true |
| 2 | Blood test | 15 | true |
| 3 | Vaccinations | 15 | true |

## 8. CRUD Operations and Application Routes

The application uses Flask routes to perform database operations.

The following routes were identified in `app.py`.

| Operation | Route | Purpose |
|---|---|---|
| Create | `POST /join` | Create a patient ticket |
| Read | `GET /queue/<int:ticket_id>` | View a patient's ticket |
| Read | `GET /queue/<int:ticket_id>/status.json` | Retrieve ticket status |
| Read | `GET /staff` | Display the staff queue |
| Update | `POST /staff/call-next` | Call the next waiting ticket |
| Update | `POST /staff/tickets/<int:ticket_id>/<action>` | Update a ticket's status |
| Update | `POST /queue/<int:ticket_id>/leave` | Mark a ticket as left |
| Delete | `POST /staff/tickets/<int:ticket_id>/delete` | Delete a mistaken ticket |
| Create | `POST /staff/services/add` | Add a service |
| Update | `POST /staff/services/<int:service_id>/edit` | Edit a service |
| Delete action | `POST /staff/services/<int:service_id>/delete` | Deactivate a service, subject to the application's deletion rules |

The application also has the following GET routes:

- `GET /`
- `GET /join`
- `GET /staff/services`

### CRUD Testing Summary

The following queue operations were tested during the project:

- Joining the queue.
- Viewing a ticket.
- Calling the next ticket.
- Marking a ticket as served.
- Marking a ticket as no-show.
- Leaving the queue.
- Deleting a mistaken ticket.
- Adding and editing services.
- Deactivating services.
- Preventing deletion of services referenced by tickets.

The database validation and persistence tests also confirmed that the records and constraints were functioning.

### Available Screenshots

The following screenshots are included in the project:

- [Current staff dashboard](screenshots/current-staff-dashboard.png)
- [Current database records](screenshots/current-database.png)
- [Rebuilt database](screenshots/rebuild-database.png)
- [Available services after seeding](screenshots/rebuild-services.png)
- [Successful ticket creation](screenshots/rebuild-ticket.png)

Week 3 interface screenshots are also available:

- [Join page on laptop](../week3/screenshots/join-laptop.png)
- [My Place on laptop](../week3/screenshots/place-laptop.png)
- [Staff dashboard on laptop](../week3/screenshots/staff-laptop.png)

**Evidence limitation:** Separate screenshots for every individual CRUD operation were not captured. The routes and database tests document the implemented operations, but the available screenshots should not be treated as visual proof of every individual action.

## 9. Database Validation

The database was tested using PostgreSQL to verify that invalid data is rejected.

Seven validation tests were completed.

| Test | Expected Result | Actual Result |
|---|---|---|
| Duplicate service name | Rejected by UNIQUE | Passed |
| Invalid ticket status | Rejected by CHECK | Passed |
| Invalid user foreign key | Rejected by FOREIGN KEY | Passed |
| Invalid service foreign key | Rejected by FOREIGN KEY | Passed |
| Zero estimated waiting time | Rejected by CHECK | Passed |
| Duplicate user email | Rejected by UNIQUE | Passed |
| Delete referenced service | Rejected by ON DELETE RESTRICT | Passed |

All seven tests passed.

### Example of a Useful Database Error

Attempting to insert a ticket with an invalid status is rejected by the `tickets_status_check` constraint.

This prevents unexpected status values from entering the database and keeps ticket states consistent.

Full validation results: [validation.md](validation.md)

## 10. Persistence and Rebuild Testing

Two important database tests were performed.

### 10.1 Docker Restart Test

The purpose was to verify that ticket records remain available after stopping and recreating the Docker containers.

Before restarting Docker, the database contained six tickets.

The following SQL query was used:

```sql
SELECT id, status, service_id, created_at
FROM tickets
ORDER BY id;
```

The initial records were:

| Ticket ID | Status | Service ID |
|---|---|---|
| 1 | served | 1 |
| 2 | waiting | 2 |
| 3 | no-show | 2 |
| 4 | left | 1 |
| 10 | waiting | 1 |
| 11 | waiting | 1 |

The Flask application was stopped, followed by:

```powershell
docker compose down
docker compose ps
```

The output showed no running containers.

The database was restarted using:

```powershell
docker compose up -d
```

After waiting for PostgreSQL to become healthy, the same SQL query was executed again.

The six ticket IDs, statuses, service IDs, and creation timestamps were unchanged.

**Result: Passed.**

The database preserved the records across the Docker restart.

**Screenshot limitation:** The original before-and-after dashboard and database screenshots were not saved. The test results were verified during execution, but the original visual evidence is unavailable.

### 10.2 Rebuild From Scratch Test

Before removing the existing database volume, a database backup was created and verified using `pg_restore --list`.

The database was then rebuilt using:

```powershell
docker compose down -v
docker compose up -d
flask --app app db upgrade
flask --app app seed
```

The following results were observed:

- PostgreSQL started successfully and became healthy.
- Both migrations were applied.
- The four database tables were recreated: `alembic_version`, `services`, `tickets`, and `users`.
- The three starting services were added.
- The CareLine homepage opened.
- The staff dashboard opened.
- The patient join form displayed the available services.
- A new ticket was successfully created and verified in PostgreSQL.

**Result: Passed.**

The database can be recreated using the project's migration and seed commands.

### 10.3 NFR-01 and NFR-02

- **NFR-01:** The My Place page was implemented to update automatically every 10 seconds. However, the automatic status change was not independently verified during the Week 3 usability test.
- **NFR-02:** No ticket is lost when the server or database restarts. The Docker persistence test passed because all six records retained their original values.

Persistence documentation: [persistence.md](persistence.md)

### Persistence Screenshots

- [Rebuilt database](screenshots/rebuild-database.png)
- [Rebuilt services](screenshots/rebuild-services.png)
- [Successful ticket creation](screenshots/rebuild-ticket.png)
- [Current staff dashboard](screenshots/current-staff-dashboard.png)
- [Current database](screenshots/current-database.png)

The current screenshots show the rebuilt database state, not the original six-ticket restart comparison.

## 11. Reflection

### Hardest Part

The hardest part was designing database constraints that accurately represent the queue rules.

The partial unique index was especially important because application-level checks alone might not prevent duplicate active tickets in situations involving repeated submissions.

I also had to understand how foreign keys and deletion restrictions protect historical queue records.

### Hardest Requirement to Make Testable

NFR-02 was challenging because simply checking whether the application works is not enough to prove persistence.

I needed to compare the ticket IDs, statuses, service IDs, and timestamps before and after restarting Docker.

The rebuild-from-scratch test was also important because it demonstrated that the application could recreate its database using migrations and seed commands.

### One Report a Staff Persona Would Want

A useful future report for Rowena would show the number of patients served, the number of patients who left, and the average waiting time for each laboratory service per day.

This would help staff identify busy services and understand how efficiently the queue is being managed.

The existing `created_at`, `called_at`, and `status` fields can support some of these future reports.

## 12. Declaration of AI and Outside Sources

I used AI assistance during the development of CareLine.

During Week 3, I used Claude to help draft document templates, suggest wording, modify and debug HTML, and review the interface against the personas.

During Week 4, I used ChatGPT to assist with PostgreSQL and Flask development, debugging, database documentation, and preparation of the final report.

I reviewed the generated suggestions, made project decisions, executed the commands, and tested the application and database myself.

I also used the following development tools and technologies:

- Python and Flask
- SQLAlchemy and Flask-Migrate
- PostgreSQL
- Docker Compose
- Git and GitHub
- Bootstrap
- Chrome DevTools and Lighthouse

The database tests, application checks, Git operations, and screenshots were performed and collected as part of my project work.

The person consulted for feedback was a graduating BS Computer Science student who was not enrolled in CCC181. The feedback and its limitations are documented in this report.