BEGIN;
CREATE SCHEMA monitor;
SET LOCAL search_path = monitor, pg_catalog;

\ir 10_catalog.sql
\ir 11_observations.sql
\ir 12_monthly.sql
\ir 20_import_log.sql
\ir 30_cases.sql
\ir 31_filing.sql
\ir 32_resolution.sql
\ir 40_grants.sql

COMMIT;
