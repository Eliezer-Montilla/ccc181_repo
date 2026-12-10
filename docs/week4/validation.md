
# Week 4 - Database Validation

## 1. Duplicate Service Name
- Test: Inserted a service with an existing name.
- Expected: Rejected by the UNIQUE constraint.
- Result: Passed.

## 2. Invalid Ticket Status
- Test: Inserted a ticket with an invalid status.
- Expected: Rejected by the CHECK constraint.
- Result: Passed.

## 3. Invalid User Foreign Key
- Test: Inserted a ticket referencing a nonexistent user.
- Expected: Rejected by the foreign key constraint.
- Result: Passed.

## 4. Invalid Service Foreign Key
- Test: Inserted a ticket referencing a nonexistent service.
- Expected: Rejected by the foreign key constraint.
- Result: Passed.

## 5. Invalid Estimated Waiting Time
- Test: Inserted a service with zero estimated minutes.
- Expected: Rejected by the CHECK constraint.
- Result: Passed.

## 6. Duplicate User Email
- Test: Inserted a user with an existing email address.
- Expected: Rejected by the UNIQUE constraint.
- Result: Passed.

## 7. Delete Restriction
- Test: Attempted to delete a service referenced by existing tickets.
- Expected: Rejected by ON DELETE RESTRICT.
- Result: Passed.
