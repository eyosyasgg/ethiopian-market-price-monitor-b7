#!/usr/bin/env bash
# Usage (repository root): bash tests/elias/run.sh
# Creates and drops the disposable database elias_test. Connection settings come from PGHOST, PGUSER, etc.
set -e
dropdb --if-exists elias_test && createdb elias_test
for f in 00_load 01_catalog 02_observation 03_monthly 04_coverage; do
  echo "=== $f"; psql -X -q -d elias_test -f tests/elias/$f.sql 2>&1
done
echo "=== Natnael's tables on top of this schema"
psql -X -q -d elias_test -v ON_ERROR_STOP=1 -c "$(git show origin/main:sql/30_cases.sql)" && echo ok
dropdb elias_test
