# Team interfaces and integration order

[Back to the team](../README.md)

Agree on these names before implementation. They are a starting convention for coordinating independent files. The team owns the database design, application code and test decisions.

## Handoffs

| Owner | Provides | Consumers |
|---|---|---|
| Elias | The `monitor` schema with market, commodity, observation, monthly prices and monthly summary objects. Agree on a summary refresh operation. | Eman imports, Eyosyas reports, Natnael links reviews, Sarda grants access. |
| Eman | A loader in `importer.py` receiving a connection and both CSV paths. Its result identifies the run, loaded and unchanged totals, and rejected lines with reasons. | Sarda connects the CLI. Everyone uses the same snapshot. |
| Eyosyas | A common calendar and five report files. Each report uses the calendar prefix and its own query. The comparison and B7 output link back to source IDs. | Sarda runs the reports, Elias measures coverage, Natnael uses a real result. |
| Natnael | Filing, queue, resolution and history operations. Filing returns the case ID and whether a new case was created. Resolution reports whether a decision was committed after the transaction completes. | Sarda connects the CLI and privileges. Eman checks preserved history. |
| Sarda | Login and role setup, command names, final grants, connection conventions and the recovery runbook. | Everyone tests with the appropriate role. |

### Confirm together before the first integration run

- Use the source IDs for markets and commodities. Keep an observation identifier stable between imports. Confirm the exact column names, types, view fields and function signatures together.
- Agree on the report inputs for start and end month, commodity, unit, price type, currency, exact flags, market, other market, area and threshold. Decide how to handle multiple qualifying prices in a single month.
- Use the three role names `price_importer`, `price_analyst` and `price_reviewer`. Use two distinct reviewer logins for concurrency. Keep credentials in private connection settings.
- Use one isolated database for verification and a second empty one for restore. Identify synthetic records and roll them back or keep them in a disposable database.

## Integration checkpoints

| When | What to exercise |
|---|---|
| Starting in parallel | Elias drafts the model, Eman checks the CSVs, Eyosyas works out expected examples, Natnael defines case states and Sarda confirms roles and CLI inputs. |
| Database objects available | In an isolated cluster apply the numbered SQL files in numeric order. Only use the demo accounts for testing. Keep `sql/report_index.sql` aside for the baseline comparison. |
| Import available | Check 327 directory entries and 66,125 observations against the source files. Run all reports with a real analyst login and cross-check the B7 evidence by hand. |
| Review available | Use one B7 observation, attempt a repeat filing and resolve a case. Reimport with review history present. Run permission, concurrency and rollback tests in isolated fixtures. |
| Before merging | Compare fixed-input coverage plans, restore into a second database, then review counts and ordered history. Check the runbook from an empty database. |

## Keeping branches independent

Each member edits only the paths in their plan. For a combined test, create a disposable local branch from current `main` in a separate clone and merge the needed work branches there. Use the latest pull request heads for forks. Keep those integration merges off the personal branches. Share any failure with the file owner.

Each pull request should link its four commits and tests. Include the test environment, the actual result, a remaining limitation if any and the design decision the author will present. The repository owner can add final links to the main README after the contributions land.
