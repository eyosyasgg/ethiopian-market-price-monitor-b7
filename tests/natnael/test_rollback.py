"""Verify failed resolution transactions leave no changes or temporary objects."""
import os
import uuid

import psycopg


def main():
    admin_dsn = os.environ.get("ADMIN_DSN")
    if not admin_dsn:
        raise SystemExit("Set environment variable ADMIN_DSN")

    # Create a fresh case using an observation without an open case.
    with psycopg.connect(admin_dsn) as conn:
        observation = conn.execute("""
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

        if not observation:
            raise AssertionError("No observation without an open case is available")

        result = conn.execute(
            "SELECT case_id, created FROM monitor.file_case(%s, %s, %s)",
            (observation[0], "Rollback test case", "normal"),
        ).fetchone()

        case_id, created = result

        if not created:
            raise AssertionError("Rollback test did not create a fresh case")

    trigger_name = "force_review_failure_" + uuid.uuid4().hex[:10]
    function_name = "force_review_failure_fn_" + uuid.uuid4().hex[:10]

    with psycopg.connect(admin_dsn) as conn:
        try:
            with conn.transaction():
                conn.execute(f"""
                    CREATE FUNCTION monitor.{function_name}()
                    RETURNS trigger LANGUAGE plpgsql AS $$
                    BEGIN
                        RAISE EXCEPTION 'intentional rollback test failure';
                    END;
                    $$;
                """)

                conn.execute(f"""
                    CREATE TRIGGER {trigger_name}
                    AFTER UPDATE OF decision ON monitor.review_case
                    FOR EACH ROW EXECUTE FUNCTION monitor.{function_name}();
                """)

                try:
                    conn.execute(
                        "SELECT monitor.resolve_case(%s, %s, %s)",
                        (case_id, "Keep", "This transaction must roll back"),
                    )
                except psycopg.Error as exc:
                    if "intentional rollback test failure" not in str(exc):
                        raise
                else:
                    raise AssertionError("Expected the deliberate trigger failure")

                raise RuntimeError("rollback the complete transaction")

        except RuntimeError as exc:
            if str(exc) != "rollback the complete transaction":
                raise

    # Verify that the resolution and audit changes were rolled back.
    with psycopg.connect(admin_dsn) as conn:
        status = conn.execute(
            "SELECT decision FROM monitor.review_case WHERE case_id = %s",
            (case_id,),
        ).fetchone()

        audit_count = conn.execute(
            "SELECT count(*) FROM monitor.resolution_audit WHERE case_id = %s",
            (case_id,),
        ).fetchone()[0]

        if status is None or status[0] is not None:
            raise AssertionError(
                f"Expected an open case; found {status}"
            )

        if audit_count != 0:
            raise AssertionError(
                f"Expected zero audit rows; found {audit_count}"
            )

        # Verify that the temporary trigger and function were also rolled back.
        trigger_exists = conn.execute(
            """
            SELECT EXISTS (
                SELECT 1
                FROM pg_trigger
                WHERE tgname = %s
                  AND NOT tgisinternal
            )
            """,
            (trigger_name,),
        ).fetchone()[0]

        function_exists = conn.execute(
            """
            SELECT to_regprocedure(%s) IS NOT NULL
            """,
            (f"monitor.{function_name}()",),
        ).fetchone()[0]

        if trigger_exists:
            raise AssertionError("Temporary failure trigger was not removed")

        if function_exists:
            raise AssertionError("Temporary failure function was not removed")

    print(
        "PASS: failed resolution rolled back; "
        "case remains open, no audit row remains, "
        "and temporary objects were removed."
    )


if __name__ == "__main__":
    main()
