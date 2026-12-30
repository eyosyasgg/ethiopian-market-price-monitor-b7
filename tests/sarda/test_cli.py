"""Run monitor.py the way a user does. Needs an imported, disposable database.

This test files and resolves one review case, so use a test database only.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = ["--start", "2025-01", "--end", "2025-12", "--commodity", "58", "--unit", "100 KG",
          "--price-type", "Retail", "--currency", "ETB", "--flags", "actual"]


def cli(login, *arguments, **settings):
    environment = {**os.environ, "PGUSER": login, **settings}
    return subprocess.run([sys.executable, str(ROOT / "monitor.py"), *map(str, arguments)],
                          capture_output=True, text=True, env=environment)


def succeeds(login, *arguments):
    done = cli(login, *arguments)
    assert done.returncode == 0, f"{arguments} failed: {done.stderr}"
    return json.loads(done.stdout)


def fails(code, message, login, *arguments, **settings):
    done = cli(login, *arguments, **settings)
    assert done.returncode == code, f"{arguments}: expected exit {code}, got {done.returncode}"
    assert message in done.stderr, f"{arguments}: expected {message!r} in {done.stderr!r}"
    assert done.stdout == "", "an error must not print a result"


def replace(option, value):
    changed = list(SERIES)
    changed[changed.index(option) + 1] = value
    return changed


def main():
    user = "demo_analyst"
    help_text = cli(user, "--help")
    assert help_text.returncode == 0
    for command in "import history compare changes coverage b7 file queue resolve cases".split():
        assert command in help_text.stdout, f"{command} is missing from the help"
    print("Help: all ten commands listed")

    # Wrong input is stopped before it reaches the database (exit code 2).
    fails(2, "YYYY-MM", user, "history", *replace("--start", "2025-13"), "--market", 3672)
    fails(2, "positive finite amount", user, "changes", *SERIES, "--market", 3672, "--threshold", 0)
    fails(2, "invalid choice", user, "history", *replace("--price-type", "Cheap"), "--market", 3672)
    # Correct format but impossible request (exit code 1).
    fails(1, "start must precede", user, "history", *replace("--end", "2024-01"), "--market", 3672)
    fails(1, "two different markets", user, "compare", *SERIES, "--market", 511, "--other-market", 511)
    print("Bad input: five mistakes refused with a clear message")

    # Reports
    history = succeeds(user, "history", *SERIES, "--market", 3672)["rows"]
    assert len(history) == 12 and history[3]["price"] is None, "April must stay missing"
    compare = succeeds(user, "compare", *SERIES, "--market", 3672, "--other-market", 511)["rows"][0]
    assert compare["matched_months"] == 11
    assert succeeds(user, "changes", *SERIES, "--market", 3672, "--threshold", 500)["rows"]
    assert len(succeeds(user, "coverage", *SERIES, "--area", "Afar")["rows"]) == 21
    b7 = succeeds(user, "b7")["b7"]
    assert [row["month"] for row in b7] == ["2025-08-01", "2025-11-01"]
    print("Reports: history, compare, changes, coverage and b7 returned the expected results")

    # A value that looks like SQL is treated as plain text.
    attack = replace("--unit", "x'; DROP TABLE monitor.observation; --")
    assert all(row["price"] is None for row in succeeds(user, "history", *attack, "--market", 3672)["rows"])
    assert len(succeeds(user, "history", *SERIES, "--market", 3672)["rows"]) == 12
    print("SQL injection attempt: treated as text, nothing was dropped")

    # From a B7 result to a decision. Each command is a new connection.
    observation = b7[1]["evidence"][-1]["second_ids"][0]
    reason = "Check this price. [CLI test]"
    fails(1, "permission denied", user, "file", observation, "--priority", "high", "--reason", reason)
    filed = succeeds("demo_reviewer", "file", observation, "--priority", "high", "--reason", reason)
    repeat = succeeds("demo_reviewer", "file", observation, "--priority", "high", "--reason", reason)
    assert repeat == {"case_id": filed["case_id"], "created": False}, "a repeat must return the same case"
    case = filed["case_id"]
    assert case in [row["case_id"] for row in succeeds("demo_reviewer", "queue")]
    decision = ("--decision", "Keep", "--reason", "Matches the source file.")
    assert succeeds("demo_reviewer", "resolve", case, *decision) == {"resolved": True}
    fails(1, "already has a decision", "demo_other_reviewer", "resolve", case, *decision)
    saved = [row for row in succeeds(user, "cases", "--observation", observation) if row["case_id"] == case]
    assert len(saved) == 1
    assert (saved[0]["status"], saved[0]["decision"], saved[0]["reviewer"]) == ("Resolved", "Keep", "demo_reviewer")
    print(f"Review: observation {observation} filed as case {case}, resolved once, second attempt refused")

    fails(1, "", user, "b7", PGHOST="127.0.0.1", PGPORT="1")
    print("No database: reported as an error")
    print("CLI: all checks passed.")


if __name__ == "__main__":
    main()
