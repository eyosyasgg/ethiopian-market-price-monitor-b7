# Eman: CSV validation and repeatable import

The importer comes from the shared reference implementation (eman.bundle, four commits).
The integrated version uses strict CSV parsing. The table summarizes the team's PostgreSQL 18.7 integration run with the WFP snapshot, including the separate validation checks.

| Check | Expected | Actual |
| --- | --- | --- |
| First import | 327 markets, 66,125 observations, 0 rejected | Same |
| Second import | 0 new, 66,452 unchanged, cases and IDs preserved | Same |
| Duplicate row, price -42 | Lines 3 and 4 rejected | Same |
| Quoted comma, blank optional fields | Accepted | Accepted |
| Price -1, unknown market, wrong field count, changed price | Line 2 rejected with reason | Same |
| Malformed header | Import refused | Refused |
| Unclosed quote | Import refused | Refused |
| Failure at last step | Nothing kept | Nothing kept |
| File hashes and flag counts | Match the CSVs | Match |

Commands, on a disposable database set up as in the [runbook](../../docs/runbook.md):

    PGUSER=demo_importer python monitor.py import
    python tests/check_validation.py
    python tests/verify.py restore_check ../results
