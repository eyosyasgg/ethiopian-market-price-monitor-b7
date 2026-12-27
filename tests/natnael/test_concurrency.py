"""Test that concurrent reviewers produce exactly one resolution and audit record."""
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
    reviewer_dsns = [
        required("REVIEWER_DSN"),
        required("REVIEWER2_DSN"),
    ]
    decisions = ("Keep", "Follow up")

    # Create a fresh review case using an observation without an open case.
    with psycopg.connect(admin_dsn) as admin:
        row = admin.execute("""
            SELECT o.observation_id
            FROM monitor.observation AS o
            WHERE NOT EXISTS (
                SELECT 1
                FROM monitor.review_case AS c
                WHERE c.observation_id = o.observation_id
                  AND c.decision IS NULL
            )
            ORDER BY o.observation_id
            LIMIT 1
        """).fetchone()

        if not row:
            raise AssertionError("No observation without an open case is available")

        observation_id = row[0]

        result = admin.execute(
            "SELECT case_id, created FROM monitor.file_case(%s, %s, %s)",
            (observation_id, "Concurrency test case", "high"),
        ).fetchone()

        case_id, created = result

        if not created:
            raise AssertionError("Concurrency test did not create a fresh case")

    barrier = Barrier(2)

    def resolve(args):
        dsn, decision = args

        with psycopg.connect(dsn) as conn:
            reviewer = conn.execute(
                "SELECT session_user"
            ).fetchone()[0]

            barrier.wait()

            success = conn.execute(
                "SELECT monitor.resolve_case(%s, %s, %s)",
                (case_id, decision, f"Concurrent decision: {decision}"),
            ).fetchone()[0]

            return {
                "reviewer": reviewer,
                "decision": decision,
                "success": success,
            }

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(resolve, zip(reviewer_dsns, decisions)))

    winners = [result for result in results if result["success"] is True]
    losers = [result for result in results if result["success"] is False]

    if len(winners) != 1 or len(losers) != 1:
        raise AssertionError(f"Expected one winner and one loser; got {results}")

    winner = winners[0]

    # Verify the final case and audit record.
    with psycopg.connect(admin_dsn) as admin:
        case = admin.execute(
            """
            SELECT decision
            FROM monitor.review_case
            WHERE case_id = %s
            """,
            (case_id,),
        ).fetchone()

        audit = admin.execute(
            """
            SELECT reviewer, decision, reason
            FROM monitor.resolution_audit
            WHERE case_id = %s
            """,
            (case_id,),
        ).fetchall()

    if case is None or case[0] != winner["decision"]:
        raise AssertionError("Final case decision does not match the winning reviewer")

    if len(audit) != 1:
        raise AssertionError(f"Expected exactly one audit row; found {len(audit)}")

    audit_reviewer, audit_decision, audit_reason = audit[0]

    if audit_reviewer != winner["reviewer"]:
        raise AssertionError("Audit reviewer does not match the winning reviewer")

    if audit_decision != winner["decision"]:
        raise AssertionError("Audit decision does not match the winning decision")

    if audit_reason != f"Concurrent decision: {winner['decision']}":
        raise AssertionError("Audit reason does not match the winning decision")

    print("PASS: concurrent reviewers produced one resolution and one matching audit record.")


if __name__ == "__main__":
    main()
