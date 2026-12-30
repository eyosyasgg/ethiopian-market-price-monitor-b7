import sys
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def connect(user=None, **kwargs):
    if user is not None:
        kwargs["user"] = user
    return psycopg.connect(**kwargs, row_factory=dict_row)


def one(conn, sql, params=None):
    return next(iter(conn.execute(sql, params).fetchone().values()))


def snapshot(admin):
    counts = {table: one(admin, f"SELECT count(*) FROM monitor.{table}") for table in (
        "market", "commodity", "observation", "import_run", "import_rejection",
        "review_case", "resolution_audit", "monthly_summary")}
    return counts, admin.execute("SELECT * FROM monitor.case_history ORDER BY case_id").fetchall()
