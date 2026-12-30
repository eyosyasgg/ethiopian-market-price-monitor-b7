# Database model and indexing: check results

Run on PostgreSQL 18 with the supplied WFP snapshot, using the test-only loader `00_load.sql`.
The schema, view and index under test are the team reference by eyosyasgg.
Command: `bash tests/elias/run.sh`. Raw output: `output.txt`.

| Check | Expected | Actual |
| --- | --- | --- |
| Load | 327 markets, 66,125 observations | Same; 96 commodities |
| Duplicate market or commodity ID | Rejected | Rejected (primary key) |
| Market without coordinates | Accepted | Accepted |
| Latitude 95 | Rejected | Rejected (check) |
| Latitude without longitude | Open question | Accepted |
| Unknown market in observation | Rejected | Rejected (foreign key) |
| Repeated series and date, also with another flag | Rejected | Rejected (unique) |
| Other unit or price type, same date | Accepted | Accepted |
| Delete a referenced market | Rejected | Rejected (foreign key) |
| Monthly summary before and after refresh | Matches hand totals | Matched |
| Coverage rows before and after index | Identical | 21 and 21, 0 differing |
| review_case and resolution_audit on this schema | Create cleanly | Created |

The [integration run](../../docs/verification.txt) also exercised the production importer and compared all 21 coverage rows before and after indexing.
