# Ethiopian Market Price Monitor

CS2030 · Section B · Group 7

This branch contains the reporting component assigned to Eyosyas and the shared WFP snapshot. The SQL and checks come from an existing worked example generated with OpenAI Codex.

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

## Integration status

The [report checks](tests/check_reports.py) depend on a populated PostgreSQL database, the `monitor` Python module and the `support` test helper. The database schema, loader, application and test harness are pending. The checks cannot run on this branch alone.

Each teammate can branch from the latest `main`, commit their own implementation and tests using their own Git account, and open a pull request.

## Data

The unmodified [market directory](wfp_markets_eth.csv) and [price snapshot](wfp_food_prices_eth.csv) come from the World Food Programme, WFP Price Database, [Ethiopia via HDX](https://data.humdata.org/dataset/wfp-food-prices-for-ethiopia), under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/legalcode). See the [source notes and checksums](Data_Source.txt).
