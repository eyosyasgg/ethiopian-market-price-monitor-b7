# Sarda: roles, CLI, permissions and recovery

The roles, grants, `monitor.py` and `tests/verify.py` come from the team's shared reference
implementation (sarda.bundle, four commits by eyosyasgg).

## Changes to the reference

- `resolve` now fails with a clear message when the case does not exist or already has a decision.
  Before, it printed `"resolved": false` and still counted as a success.
- `tests/demo_roles.sql` can be run more than once. Before, the second run stopped with an error.

## Team integration run

On PostgreSQL 18.7, `python tests/sarda/run_checks.py` completed successfully. All 39 permissions checks and the CLI checks passed. Restoring the backup reproduced the table counts and the history of all three cases. See the [run log](../../docs/verification.txt).
