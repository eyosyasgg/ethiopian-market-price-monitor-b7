"""Verify a failed transaction leaves neither a resolution nor an audit row."""
import os
import uuid

import psycopg


def main():
    admin_dsn = os.environ.get("ADMIN_DSN")
    if not admin_dsn:
        raise SystemExit("Set environment variable ADMIN_DSN")

    with psycopg.connect(admin_dsn) as conn:
        observation = conn.execute(
            "SELECT observation_id FROM monitor.observation ORDER BY observation_id LIMIT 1"
        ).fetchone()
        if not observation:
            raise AssertionError("No source observation is available")
        case_id = conn.execute(
            "SELECT case_id FROM monitor.file_case(%s, %s, %s)",
            (observation[0], "Rollback test case", "normal"),
        ).fetchone()[0]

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

    with psycopg.connect(admin_dsn) as conn:
        status = conn.execute(
            "SELECT decision FROM monitor.review_case WHERE case_id = %s", (case_id,)
        ).fetchone()[0]
        audit_count = conn.execute(
            "SELECT count(*) FROM monitor.resolution_audit WHERE case_id = %s", (case_id,)
        ).fetchone()[0]
        assert status is None, f"Expected Open case; found {status}"
        assert audit_count == 0, f"Expected zero audit rows; found {audit_count}"
    print("PASS: failed resolution rolled back; case remains open and no audit row remains.")


if __name__ == "__main__":
    main()
