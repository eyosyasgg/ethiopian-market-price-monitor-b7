# Runbook: set up, use, back up and restore

This guide takes an empty computer to a working market price monitor.
Use Git Bash on Windows. Run every command from the project folder.

## 1. What you need

- PostgreSQL 16 or later, with `psql`, `pg_dump` and `pg_restore`
- Python 3.10 or later
- `python -m pip install -r requirements.txt`
- The whole team's files in one folder, including `sql/schema.sql` and `tests/check_review.py`

## 2. Check everything with one command

    python tests/sarda/run_checks.py

It starts a temporary PostgreSQL server, sets up the database, loads the data, runs all the
checks, restores a backup and deletes the server. It needs no password.

## 3. Set up a database by hand

Use a server made only for testing. The demo logins have no passwords, so this server accepts
local connections without one. Never do this on a shared server.

    initdb -D ../b7-data -U postgres --auth=trust -E UTF8 --locale=C
    pg_ctl -D ../b7-data -o "-p 5544" -l ../b7-server.log -w start
    export PGHOST=127.0.0.1 PGPORT=5544 PGUSER=postgres PGDATABASE=market_monitor
    createdb market_monitor
    psql -X -v ON_ERROR_STOP=1 -f sql/roles.sql -f sql/schema.sql -f tests/demo_roles.sql

The order matters. Roles come first because the permissions name them. `sql/schema.sql` creates the
tables, functions and permissions in one transaction, so a failure leaves nothing half made.

## 4. Load the prices

    PGUSER=demo_importer python monitor.py import

Expected: 327 markets, 66,125 observations, 0 rejected. Running it again adds nothing new.

## 5. Read the reports

    PGUSER=demo_analyst python monitor.py b7
    PGUSER=demo_analyst python monitor.py history --start 2025-01 --end 2025-12 --commodity 58 \
        --market 3672 --unit "100 KG" --price-type Retail --currency ETB --flags actual

`python monitor.py --help` lists all the commands.

## 6. Review a price

    PGUSER=demo_reviewer python monitor.py file 52524 --priority high --reason "Check the August price"
    PGUSER=demo_reviewer python monitor.py queue
    PGUSER=demo_reviewer python monitor.py resolve 1 --decision Keep --reason "Matches the source file"
    PGUSER=demo_analyst python monitor.py cases

Use the case number that `file` prints. The source price never changes.

## 7. Who can do what

| Role | Can | Cannot |
| --- | --- | --- |
| `price_importer` | Load data, refresh the summary | Open cases, change or delete prices |
| `price_analyst` | Read reports and case history | Open, resolve or edit cases |
| `price_reviewer` | Everything an analyst can, plus open and resolve cases | Change prices or the audit history |

The three roles are groups and cannot log in. People get their own login inside a group.

## 8. Back up and restore

Back up the database, then restore it into a different, empty one.

    pg_dump --format=custom --file ../monitor.dump market_monitor
    createdb restore_check
    pg_restore --exit-on-error --single-transaction --dbname restore_check ../monitor.dump

Compare the two. The numbers must be the same.

    for db in market_monitor restore_check; do
      psql -X -At -d $db -c "SELECT count(*) FROM monitor.observation" -c "SELECT count(*) FROM monitor.case_history"
    done

- `pg_dump` saves one database. It does not save roles, because they belong to the whole server.
  On a new server, run `sql/roles.sql` before restoring.
- Keep backup files outside Git.

## 9. If the server crashes

PostgreSQL writes each change to the write-ahead log (WAL) before it changes the table files.
After a crash, it reads the log when it starts. Committed work is kept and unfinished work is dropped.
WAL protects from a crash. It does not replace a backup if the disk is lost.

## 10. Stop the test server

    pg_ctl -D ../b7-data -m fast stop

## Common problems

| Message | Reason |
| --- | --- |
| `permission denied` | This login is not allowed to do it. Check `PGUSER`. |
| `role ... does not exist` | `sql/roles.sql` or `tests/demo_roles.sql` was not run |
| `schema "monitor" already exists` | The setup was already done in this database |
| `command not found: psql` | PostgreSQL's `bin` folder is not in PATH |
