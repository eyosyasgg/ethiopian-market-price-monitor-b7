"""Check what each login can and cannot do. Needs an imported database.

Every statement runs inside a transaction that is rolled back, so the data
does not change. Connection settings come from PGHOST, PGPORT and PGDATABASE.
"""
import sys
from pathlib import Path

import psycopg
from psycopg.errors import InsufficientPrivilege

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from support import connect, one

READ_PRICES = "SELECT * FROM monitor.monthly_prices LIMIT 1"
READ_CASES = "SELECT * FROM monitor.case_history LIMIT 1"
READ_QUEUE = "SELECT * FROM monitor.review_queue LIMIT 1"
FILE_CASE = "SELECT * FROM monitor.file_case(1, 'Permission test', 'normal')"
RESOLVE_CASE = "SELECT monitor.resolve_case(1, 'Keep', 'Permission test')"
ADD_MARKET = "INSERT INTO monitor.market (market_id, name, country_code) VALUES (990001, 'Test', 'ETH')"
REFRESH = "SELECT monitor.refresh_summary()"
# No WHERE here: a WHERE also needs SELECT, and would hide a wrong UPDATE or DELETE right.
CHANGE_PRICE = "UPDATE monitor.observation SET price = 0"
DELETE_PRICE = "DELETE FROM monitor.observation"
EDIT_CASE = "UPDATE monitor.review_case SET priority = 'high'"
EDIT_AUDIT = "UPDATE monitor.resolution_audit SET reason = 'changed'"
DELETE_AUDIT = "DELETE FROM monitor.resolution_audit"
DROP_TABLE = "DROP TABLE monitor.observation"

RULES = {
    "demo_analyst": {
        "can": [READ_PRICES, READ_CASES],
        "cannot": [READ_QUEUE, FILE_CASE, RESOLVE_CASE, ADD_MARKET, REFRESH, CHANGE_PRICE,
                   DELETE_PRICE, EDIT_CASE, EDIT_AUDIT, DELETE_AUDIT, DROP_TABLE],
    },
    "demo_reviewer": {
        "can": [READ_PRICES, READ_CASES, READ_QUEUE, FILE_CASE, RESOLVE_CASE],
        "cannot": [ADD_MARKET, REFRESH, CHANGE_PRICE, DELETE_PRICE, EDIT_CASE, EDIT_AUDIT,
                   DELETE_AUDIT, DROP_TABLE],
    },
    "demo_importer": {
        "can": [ADD_MARKET, REFRESH],
        "cannot": [READ_CASES, READ_QUEUE, FILE_CASE, RESOLVE_CASE, CHANGE_PRICE, DELETE_PRICE,
                   EDIT_CASE, EDIT_AUDIT, DELETE_AUDIT, DROP_TABLE],
    },
}


def allowed(connection, statement):
    try:
        with connection.transaction(force_rollback=True):
            connection.execute(statement)
    except InsufficientPrivilege:
        return False
    return True


def main():
    total = 0
    for login, rules in RULES.items():
        with connect(login, autocommit=True) as connection:
            assert one(connection, "SELECT session_user") == login
            for statement in rules["can"]:
                assert allowed(connection, statement), f"{login} should be allowed: {statement}"
            for statement in rules["cannot"]:
                assert not allowed(connection, statement), f"{login} should be denied: {statement}"
        total += len(rules["can"]) + len(rules["cannot"])
        print(f"{login}: {len(rules['can'])} allowed, {len(rules['cannot'])} denied, as expected")

    with connect(autocommit=True) as admin:
        with admin.transaction(force_rollback=True):
            admin.execute("CREATE ROLE demo_stranger LOGIN")
            admin.execute("SET LOCAL ROLE demo_stranger")
            try:
                admin.execute(READ_PRICES)
            except InsufficientPrivilege:
                print("A login with no group role: denied, as expected")
            else:
                raise AssertionError("a login with no group role can read prices")
        roles = admin.execute("""
            SELECT rolname FROM pg_roles
            WHERE rolname LIKE 'price\\_%' AND (rolcanlogin OR rolsuper OR rolcreaterole OR rolcreatedb)
        """).fetchall()
        assert roles == [], f"group roles have too much power: {roles}"
    print(f"Permissions: {total + 1} checks passed. No data was changed.")


if __name__ == "__main__":
    try:
        main()
    except psycopg.OperationalError as error:
        raise SystemExit(f"Cannot connect: {error}")
