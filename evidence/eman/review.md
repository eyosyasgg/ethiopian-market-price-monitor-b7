# Eman: CSV validation and repeatable import

The importer comes from the shared reference implementation (eman.bundle, four commits).
The `strict` CSV fix and `tests/check_validation.py` were added with Claude's help.
The results below come from Claude's run on 29 December 2026, PostgreSQL 16.16, using
the four bundles on base 56fe693. Replace them with your own run before submitting.

| Check | Expected | Actual |
| --- | --- | --- |
| First import | 327 markets, 66,125 observations, 0 rejected | Same |
| Second import | 0 new, 66,452 unchanged, cases and IDs preserved | Same |
| Duplicate row, price -42 | Lines 3 and 4 rejected | Same |
| Quoted comma, blank optional fields | Accepted | Accepted |
| Price -1, unknown market, wrong field count, changed price | Line 2 rejected with reason | Same |
| Malformed header | Import refused | Refused |
| Unclosed quote | Import refused | Before the fix: committed, two rows became one rejection. After: refused |
| Failure at last step | Nothing kept | Nothing kept |
| File hashes and flag counts | Match the CSVs | Match |

Commands, on a disposable database set up as in the integration note:

    PGUSER=demo_importer python monitor.py import
    python tests/check_validation.py
    python tests/verify.py restore_check ../results

Still open: the team must choose one version of the review workflow, and the review case
for the reimport test should be agreed with Natnael (verify.py creates its own).
