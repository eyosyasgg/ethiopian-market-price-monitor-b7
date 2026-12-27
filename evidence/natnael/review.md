# Natnael — Review Workflow, Audit and Concurrency

## 1. Scope

My assigned component implements the review workflow for suspicious or questionable market-price observations.

It includes:
- Review-case storage.
- Prevention of duplicate open cases for the same observation.
- Idempotent case filing.
- High-priority and normal-priority review cases.
- An open review queue.
- Case resolution.
- Automatic resolution audit history.
- Protection against resolving an already-resolved case.
- Concurrency-safe resolution.
- Transaction rollback protection.

## 2. Database integration

The implementation uses the shared `monitor` schema.

It depends on the following tables from the database model:
- `monitor.observation`
- `monitor.market`
- `monitor.commodity`

The shared observation table provides the observation ID, date, market ID, commodity ID, unit, price type, currency, price flag and price.

### Integration compatibility

The implementation was checked against Elias's database model.

The following compatibility points were verified:
- The shared observation table uses a BIGINT observation ID.
- The market and commodity tables contain their IDs and names.
- The shared loader creates the tables under the `monitor` schema.
- The review SQL files explicitly reference the `monitor` schema.
- The three review SQL files on the current main branch match those on Elias's published branch.

Elias's recorded integration results confirm that `review_case` and `resolution_audit` were successfully created on top of the shared database schema.

This confirms table-creation compatibility. It does not establish that the complete review workflow has passed its tests.

## 3. Implementation files

- `sql/30_cases.sql`: Creates review cases, resolution audit storage and the one-open-case-per-observation constraint.
- `sql/31_filing.sql`: Implements case filing and the open review queue.
- `sql/32_resolution.sql`: Implements case resolution, automatic audit recording and case history.

## 4. Test files

- `tests/natnael/cases.sql`: Tests valid and invalid case filing, duplicate prevention, and filing again after a case is resolved.
- `tests/natnael/queue.sql`: Tests repeated filing and priority-based queue ordering.
- `tests/natnael/audit.sql`: Tests the three possible decisions, audit information, direct SQL auditing, already-resolved protection and source-price immutability.
- `tests/natnael/test_concurrency.py`: Tests two reviewers attempting to resolve the same case concurrently.
- `tests/natnael/test_rollback.py`: Tests that a failed resolution transaction leaves the case open and does not retain an audit record.

## 5. Concurrency and transaction design

### Filing

The filing function locks the matching source observation row before checking for an existing open case.

This serializes simultaneous filing requests for the same observation and prevents duplicate open cases.

If an open case already exists, the function returns its existing ID instead of creating another case.

### Resolution

The resolution function updates only cases whose decision is still NULL.

When two reviewers attempt to resolve the same case, PostgreSQL's row locking ensures that only one successful resolution is recorded. The competing request returns false after the first resolution commits.

### Audit history

An AFTER UPDATE trigger records the reviewer, resolution time, decision and reason.

The audit record is written within the same transaction as the resolution. If that transaction fails, both changes are rolled back.

## 6. Execution status

The following checks have been completed:
- Reviewed the four reference milestones in the Natnael bundle.
- Compared the current review SQL implementation with the reference implementation.
- Checked compatibility with Elias's shared database schema.
- Reviewed the shared integration results confirming successful creation of the two review tables.
- Prepared the SQL and Python tests for the review component.
- Installed Python and the Psycopg driver in the local project environment.

The complete review test suite has not yet been executed.

The current local Windows workspace does not have a detected PostgreSQL server or PostgreSQL command-line client. The full tests require a configured PostgreSQL database, loaded observations and the appropriate reviewer accounts.

Therefore, no claim is made that the complete filing, queue, resolution, audit, concurrency or rollback tests have passed.

## 7. Remaining integration requirements

Before final verification:
1. Install or access the shared PostgreSQL test database.
2. Load the shared schema and source observations.
3. Apply `30_cases.sql`, `31_filing.sql` and `32_resolution.sql` in order.
4. Configure the required reviewer permissions and database connections.
5. Execute the SQL tests and Python concurrency and rollback tests.
6. Record the actual results separately from previously recorded integration results.

