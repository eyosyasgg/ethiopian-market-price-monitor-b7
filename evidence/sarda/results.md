# Sarda: roles, CLI, permissions and recovery

The roles, grants, `monitor.py` and `tests/verify.py` come from the team's shared reference
implementation (sarda.bundle, four commits by eyosyasgg).

## Changes to the reference

- `resolve` now fails with a clear message when the case does not exist or already has a decision.
  Before, it printed `"resolved": false` and still counted as a success.
- `tests/demo_roles.sql` can be run more than once. Before, the second run stopped with an error.

## Needed from the team

These two files are not in the repository yet and are not part of this branch. The full check needs both.

- `sql/schema.sql`, the shared setup file
- `tests/check_review.py`, from Natnael's reference bundle

## Results

Run `python tests/sarda/run_checks.py` with the whole team files in one folder. Results will be added after my own run.
