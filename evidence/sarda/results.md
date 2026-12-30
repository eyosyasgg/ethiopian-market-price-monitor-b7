# Sarda: roles, CLI, permissions and recovery

The roles, grants, `monitor.py` and `tests/verify.py` come from the team's shared reference
implementation (sarda.bundle, four commits by eyosyasgg). The changes below, the new tests and the
runbook were written with Claude's help.

## Changes to the reference

- `resolve` now fails with a clear message when the case does not exist or already has a decision.
  Before, it printed `"resolved": false` and still counted as a success.
- `tests/demo_roles.sql` can be run more than once. Before, the second run stopped with an error.

## Needed from the team

These two files are not in the repository yet and are not part of this branch. The full check needs both.

- `sql/schema.sql`, the shared setup file
- `tests/check_review.py`, from Natnael's reference bundle

## Results

These results come from Claude's run on 30 December 2026: PostgreSQL 16.16 and Python 3.13 on Linux, with
those two files, main, work/elias (7061d15), work/eman (2d9d434) and work/natnael-final (a2513da) combined.
Replace them with your own run before submitting.

Command: `python tests/sarda/run_checks.py`

| Check | Expected | Actual |
| --- | --- | --- |
| Roles and demo logins, run twice | No error | Same |
| Import by `demo_importer` | 327 markets, 66,125 observations, 0 rejected | Same |
| Analyst | 2 actions allowed, 11 denied | Same |
| Reviewer | 5 allowed, 8 denied | Same |
| Importer | 2 allowed, 10 denied | Same |
| Login with no group role | Denied | Denied |
| Five wrong inputs to the CLI | Refused with a message | Same |
| Text that looks like SQL in `--unit` | Treated as text | Same |
| File, repeat, resolve, resolve again | One case, one decision, last one refused | Same |
| Restore into an empty database | Same counts and case history | Same |

The permission test was also checked for mistakes. Five wrong permissions were added one at a time, such as
letting a reviewer change prices. The test failed each time, as it should.
