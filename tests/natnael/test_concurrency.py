"""Two-session race test. Set ADMIN_DSN, REVIEWER_DSN and REVIEWER2_DSN."""
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import psycopg


def required(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Set environment variable {name}")
    return value


def main():
    admin_dsn = required("ADMIN_DSN")
    reviewer_dsns = [required("REVIEWER_DSN"), required("REVIEWER2_DSN")]

    with psycopg.connect(admin_dsn) as admin:
        row = admin.execute(
            "SELECT observation_id FROM monitor.observation ORDER BY observation_id LIMIT 1"
        ).fetchone()
        if not row:
            raise AssertionError("No source observation is available")
        observation_id = row[0]
        case_id = admin.execute(
            "SELECT case_id FROM monitor.file_case(%s, %s, %s)",
            (observation_id, "Concurrency test case", "high"),
        ).fetchone()[0]

    barrier = Barrier(2)

    def resolve(args):
        dsn, decision = args
        with psycopg.connect(dsn) as conn:
            barrier.wait()
            return conn.execute(
                "SELECT monitor.resolve_case(%s, %s, %s)",
                (case_id, decision, f"Concurrent decision: {decision}"),
            ).fetchone()[0]

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(resolve, zip(reviewer_dsns, ("Keep", "Follow up"))))

    if sorted(results) != [False, True]:
        raise AssertionError(f"Expected one winner and one loser; got {results}")

    with psycopg.connect(admin_dsn) as admin:
        audit_count = admin.execute(
            "SELECT count(*) FROM monitor.resolution_audit WHERE case_id = %s",
            (case_id,),
        ).fetchone()[0]
        case_count = admin.execute(
            "SELECT count(*) FROM monitor.review_case WHERE case_id = %s AND decision IS NOT NULL",
            (case_id,),
        ).fetchone()[0]

    assert audit_count == 1, f"Expected exactly one audit row; got {audit_count}"
    assert case_count == 1, f"Expected one resolved case; got {case_count}"
    print("PASS: two concurrent reviewers produced one resolution and one audit row.")


if __name__ == "__main__":
    main()
