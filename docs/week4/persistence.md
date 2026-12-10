
# Week 4 - Database Persistence Test

## Objective
Verify that PostgreSQL data remains intact after restarting the database container.

## Test Setup
- Database: CareLine
- Database system: PostgreSQL 17
- Container: careline-db
- Total tickets: 5
- Services used: Urinalysis and Blood test

## Ticket Records Before Restart

| Ticket ID | Service | Status |
|---|---|---|
| 1 | Urinalysis | Served |
| 2 | Blood test | Waiting |
| 3 | Blood test | No-show |
| 4 | Urinalysis | Left |
| 10 | Urinalysis | Waiting |

## Procedure
1. Created five ticket records across two services.
2. Verified ticket records using PostgreSQL.
3. Restarted the database using `docker compose restart db`.
4. Queried the database again after restarting.

## Result
All five ticket records remained in the database after restarting the PostgreSQL container. Their original statuses were preserved.

## Conclusion
The CareLine PostgreSQL database successfully retains its data after a container restart.
