"""Run every integration check with one command, from the project folder:

    python tests/sarda/run_checks.py

It starts its own temporary PostgreSQL server, so it needs no password and
never touches your other databases. The server is deleted at the end.
Needs the PostgreSQL programs (initdb, pg_ctl, psql, pg_dump) and psycopg.
"""
import glob
import os
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NEEDED = {"sql/10_catalog.sql": "merge work/elias", "tests/check_plan.py": "merge work/elias",
          "importer.py": "merge work/eman", "tests/check_import.py": "merge work/eman",
          "sql/30_cases.sql": "in main", "sql/reports/b7.sql": "in main",
          "sql/schema.sql": "shared file, from the group chat",
          "tests/check_review.py": "from Natnael's ZIP"}


def find_programs():
    found = shutil.which("initdb")
    if found:
        return Path(found).parent
    folders = glob.glob(r"C:\Program Files\PostgreSQL\*\bin") + glob.glob("/usr/lib/postgresql/*/bin")
    folders += glob.glob("/Library/PostgreSQL/*/bin") + glob.glob("/opt/homebrew/opt/postgresql*/bin")
    folders = [folder for folder in folders if shutil.which("initdb", path=folder)]
    if not folders:
        raise SystemExit("PostgreSQL was not found. Install it, or add its bin folder to PATH.")
    return Path(max(folders, key=lambda folder: int("0" + "".join(filter(str.isdigit, folder)))))


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return str(probe.getsockname()[1])


def main():
    missing = [f"  {path}  ({source})" for path, source in NEEDED.items() if not (ROOT / path).exists()]
    if missing:
        raise SystemExit("Some team files are not here yet:\n" + "\n".join(missing))
    programs = find_programs()
    port = free_port()
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PG")}
    environment.update(PATH=f"{programs}{os.pathsep}{os.environ['PATH']}", PGHOST="127.0.0.1", PGPORT=port,
                       PGUSER="postgres", PGCONNECT_TIMEOUT="10", PYTHONUTF8="1", PGCLIENTENCODING="UTF8")

    def run(title, *command, **settings):
        print(f"\n=== {title}", flush=True)
        subprocess.run([str(part) for part in command], cwd=ROOT, env={**environment, **settings}, check=True)

    def program(name):
        return shutil.which(name, path=str(programs)) or name

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        data = Path(folder) / "data"
        subprocess.run([program("initdb"), "-D", str(data), "-U", "postgres", "--auth=trust", "-E", "UTF8",
                        "--locale=C"], check=True, stdout=subprocess.DEVNULL, env=environment)
        with (data / "postgresql.conf").open("a") as settings:
            settings.write(f"\nlisten_addresses = '127.0.0.1'\nport = {port}\nunix_socket_directories = ''\n")
        subprocess.run([program("pg_ctl"), "-D", str(data), "-l", str(Path(folder) / "server.log"), "-w", "start"],
                       check=True, stdout=subprocess.DEVNULL, env=environment)
        try:
            database = {"PGDATABASE": "market_monitor"}
            for name in ("market_monitor", "restore_check"):
                subprocess.run([program("createdb"), name], check=True, env=environment)
            roles = [program("psql"), "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "sql/roles.sql"]
            run("Roles, tables and permissions", *roles, "-f", "sql/schema.sql", "-f", "tests/demo_roles.sql", **database)
            run("Roles again (must be safe to repeat)", *roles, "-f", "tests/demo_roles.sql", **database)
            run("Import", sys.executable, "monitor.py", "import", PGUSER="demo_importer", **database)
            run("Team checks, backup and restore", sys.executable, "tests/verify.py", "restore_check",
                Path(folder) / "results", **database)
            run("Permissions", sys.executable, "tests/sarda/test_permissions.py", **database)
            run("Commands", sys.executable, "tests/sarda/test_cli.py", **database)
        finally:
            subprocess.run([program("pg_ctl"), "-D", str(data), "-m", "fast", "-w", "stop"],
                           stdout=subprocess.DEVNULL, env=environment)
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"\nFAILED: {error}")
