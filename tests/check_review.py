import time
from concurrent.futures import ThreadPoolExecutor

from psycopg.errors import DivisionByZero

from support import connect, one


def file_case(conn, observation, priority="high"):
    return conn.execute("SELECT * FROM monitor.file_case(%s, %s, %s)",
                        (observation, "[VERIFY] Check the source observation behind the report.", priority)).fetchone()


def resolve(conn, case, decision):
    return one(conn, "SELECT monitor.resolve_case(%s, %s, %s)",
               (case, decision, "[VERIFY] Compared with the observations in the result window."))


def verify_review(admin, reviewer, first_obs, second_obs, supporting_obs):
    case = file_case(reviewer, first_obs)
    assert case["created"]
    assert file_case(reviewer, first_obs) == {"case_id": case["case_id"], "created": False}
    case_id = case["case_id"]
    rollback_id = file_case(reviewer, second_obs, "normal")["case_id"]
    high_id = file_case(reviewer, supporting_obs, "high")["case_id"]
    assert [r["case_id"] for r in reviewer.execute("""
        SELECT case_id FROM monitor.review_queue
        ORDER BY CASE priority WHEN 'high' THEN 0 ELSE 1 END, opened_at, case_id
    """)] == [case_id, high_id, rollback_id]
    try:
        with reviewer.transaction():
            assert resolve(reviewer, rollback_id, "Keep")
            reviewer.execute("SELECT 1 / 0")
    except DivisionByZero:
        pass
    assert one(admin, "SELECT status FROM monitor.case_history WHERE case_id = %s", (rollback_id,)) == "Open"
    assert one(admin, "SELECT count(*) FROM monitor.resolution_audit WHERE case_id = %s", (rollback_id,)) == 0

    def rival(connection):
        return resolve(connection, case_id, "Follow up")

    with connect("demo_other_reviewer", autocommit=True, options="-c statement_timeout=10000") as other:
        with ThreadPoolExecutor(max_workers=1) as pool:
            with reviewer.transaction():
                assert one(reviewer, "SHOW transaction_isolation") == "read committed"
                assert resolve(reviewer, case_id, "Keep")
                attempt = pool.submit(rival, other)
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    if reviewer.info.backend_pid in one(admin, "SELECT pg_blocking_pids(%s)", (other.info.backend_pid,)):
                        break
                    time.sleep(0.025)
                else:
                    raise AssertionError("second backend never reported a lock wait")
            assert attempt.result() is False
    assert admin.execute("""
        SELECT reviewer, decision FROM monitor.resolution_audit WHERE case_id = %s
    """, (case_id,)).fetchall() == [{"reviewer": "demo_reviewer", "decision": "Keep"}]
    with admin.transaction(force_rollback=True):
        admin.execute("""UPDATE monitor.review_case SET decision = 'Follow up', resolution_reason = 'Direct SQL check'
                         WHERE case_id = %s""", (rollback_id,))
        assert one(admin, "SELECT decision FROM monitor.resolution_audit WHERE case_id = %s",
                   (rollback_id,)) == "Follow up"
        assert one(admin, "SELECT reviewer = session_user FROM monitor.resolution_audit WHERE case_id = %s",
                   (rollback_id,))
    print(f"Review: observation {first_obs} filed as case {case_id}; repeat filing returned the same open case.")
    print("Queue: high priority first and oldest first within high. Concurrent resolution: observed lock wait, one commit and one audit row.")
    print("Rollback after successful write preserved Open status and zero audit rows; direct SQL resolution triggered auditing.")
