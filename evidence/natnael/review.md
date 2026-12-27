# Natnael — Review workflow evidence

## Scope
Implemented review-case storage, idempotent filing, priority queue, resolution, audit history, concurrency check and rollback check.

## Integration assumptions
- Elias creates `monitor.observation`, `monitor.market` and `monitor.commodity`.
- `monitor.observation.observation_id` is a BIGINT primary key.
- The observation table contains `observed_on`, `market_id`, `commodity_id`, `unit`, `price_type`, `currency`, `price_flag` and `price`.
- Sarda creates the `price_reviewer` role and grants reviewers EXECUTE on `monitor.file_case` and `monitor.resolve_case`, and SELECT on `monitor.review_queue` and `monitor.case_history`.
- Run scripts in order: `30_cases.sql`, `31_filing.sql`, `32_resolution.sql`.

## Tests included
- `tests/natnael/cases.sql`: valid/invalid cases, duplicate open case, and filing again after resolution.
- `tests/natnael/queue.sql`: idempotent filing and high-priority/oldest-first queue ordering.
- `tests/natnael/audit.sql`: all decisions, direct SQL audit trigger, reviewer/time/reason fields, already-resolved protection and unchanged source price.
- `tests/natnael/test_concurrency.py`: two reviewer sessions racing to resolve one case; expects one success and one audit row.
- `tests/natnael/test_rollback.py`: deliberate failure after the resolution update; expects the case to remain open and no audit row to persist.

## Execution status
Not run in this workspace because the shared PostgreSQL schema and database setup are not present in the current repository snapshot. These are test scripts, not claimed test results. Run them after the team's schema, importer and reviewer logins are installed.

## Concurrency and transaction design
Filing locks the matching source observation row before checking for an open case, so concurrent filing requests for the same observation serialize. Resolution updates only rows whose decision is still NULL. PostgreSQL row locking makes a competing resolution wait; after the first transaction commits, the second update no longer matches. The AFTER UPDATE trigger writes the audit row in the same transaction, so a failed transaction rolls back both the decision and its audit record.
