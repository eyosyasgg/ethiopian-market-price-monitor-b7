"""Integration evidence. Run once against a fresh, imported verification database."""

import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

from support import connect, one, snapshot
from check_access import denied
from check_import import verify_import
from check_plan import verify_plan
from check_reports import verify_fixtures, verify_reports
from check_review import verify_review


def verify_restore(admin, destination, directory):
    if destination == admin.info.dbname:
        raise ValueError("restore destination must be different from the source")
    with connect(dbname=destination, autocommit=True) as target:
        assert one(target, "SELECT to_regnamespace('monitor')") is None, "restore target must be empty"
        archive = directory / "monitor.dump"
        subprocess.run(["pg_dump", "--format=custom", "--file", str(archive), admin.info.dbname], check=True)
        subprocess.run(["pg_restore", "--exit-on-error", "--single-transaction", "--dbname", destination,
                        str(archive)], check=True)
        counts, history = snapshot(admin)
        assert snapshot(target) == (counts, history)
        print("Restore verified:", counts)
        print(f"Review history identical across databases ({len(history)} cases).")


def main():
    if len(sys.argv) != 3 or not os.environ.get("PGDATABASE"):
        raise SystemExit("Usage: PGDATABASE=<fresh imported test database> python tests/verify.py <empty restore database> <evidence directory>")
    directory = Path(sys.argv[2])
    directory.mkdir(parents=True, exist_ok=True)
    with connect(autocommit=True) as admin, connect("demo_analyst", autocommit=True) as analyst, \
         connect("demo_reviewer", autocommit=True) as reviewer, connect("demo_importer", autocommit=True) as importer:
        assert one(admin, "SELECT count(*) FROM monitor.review_case") == 0, "use a fresh verification database"
        print(one(admin, "SELECT version()"))
        observations = verify_reports(analyst)
        verify_fixtures(admin)
        denied(analyst, "SELECT monitor.file_case(1, 'Unauthorized', 'normal')")
        denied(analyst, "UPDATE monitor.review_case SET priority = 'high'")
        denied(reviewer, "UPDATE monitor.observation SET price = 0")
        denied(reviewer, "UPDATE monitor.resolution_audit SET reason = 'Unauthorized'")
        denied(importer, "SELECT monitor.file_case(1, 'Unauthorized', 'normal')")
        print("Role tests: analyst and importer cannot file; reviewer cannot update source prices or audit records.")
        verify_review(admin, reviewer, *observations)
        with TemporaryDirectory() as work:
            verify_import(admin, importer, Path(work))
            verify_plan(admin, directory)
            verify_restore(admin, sys.argv[1], Path(work))
        print("All integration checks passed.")


if __name__ == "__main__":
    main()
