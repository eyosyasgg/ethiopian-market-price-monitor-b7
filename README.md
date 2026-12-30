# Ethiopian Market Price Monitor

CS2030 · Section B · Group 7

The monitor imports WFP price observations into PostgreSQL, compares monthly prices and lets reviewers record decisions about individual observations.

## Run the project

Install Python 3.10+ and PostgreSQL 16+ with the server and command-line tools on your PATH. From the repository root, use a virtual environment and run as a regular user.

```sh
python -m pip install -r requirements.txt
python tests/sarda/run_checks.py
```

The runner starts an isolated temporary PostgreSQL server on localhost, imports the snapshot, checks the reports and review workflow, verifies a backup in a second database and tests the permissions and CLI. It removes the test server when finished. Use a private development machine because the temporary server allows passwordless local connections.

See the [runbook](docs/runbook.md) for manual setup and the [verification log](docs/verification.txt) for the integration run. The snapshot loaded 327 markets and 66,125 observations. B7 identified Chifra in August 2025 and Abaala in November 2025.

## Reports

Each report uses the [shared calendar and series filters](sql/reports/calendar.sql). The application combines the calendar with one of these queries and binds the selected parameters.

| Query | Result |
| --- | --- |
| [Price history](sql/reports/history.sql) | Every selected month, including gaps |
| [Market comparison](sql/reports/compare.sql) | Matched prices, signed differences and excluded months |
| [Changes](sql/reports/changes.sql) | Price changes between consecutive months that meet the threshold |
| [Coverage](sql/reports/coverage.sql) | Distinct months per market and source flag |
| [B7 comparison](sql/reports/b7.sql) | Four months of evidence for each qualifying result |

B7 compares retail wheat flour (58) in Chifra (3672) and Abaala (511) during 2025. Prices are in ETB per 100 KG with the exact flag `actual`. Both markets must have prices in all four months. Exactly one market must exceed its own high from the previous three calendar months.

## Team responsibilities and checks

| Member | Component | Verification |
| --- | --- | --- |
| Elias | [Database model](docs/model.svg) and [index](sql/report_index.sql) | [Model and coverage checks](tests/elias/RESULTS.md) |
| Eman | [CSV import](importer.py) | [Validation tests](tests/check_validation.py) |
| Eyosyas | [Reports and B7](sql/reports/) | [Report and edge case tests](tests/check_reports.py) |
| Natnael | [Case filing](sql/31_filing.sql) and [audit](sql/32_resolution.sql) | [Concurrency and rollback tests](tests/natnael/) |
| Sarda | [Command line](monitor.py) and [permissions](sql/40_grants.sql) | [CLI and access checks](tests/sarda/) and [restore test](tests/verify.py) |

## Data

The unmodified [market directory](wfp_markets_eth.csv) and [price snapshot](wfp_food_prices_eth.csv) come from the World Food Programme, WFP Price Database, [Ethiopia via HDX](https://data.humdata.org/dataset/wfp-food-prices-for-ethiopia), under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/legalcode). See the [source notes and checksums](Data_Source.txt).
