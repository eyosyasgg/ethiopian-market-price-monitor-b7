from support import ROOT, one
from monitor import B7, report, report_sql


def verify_plan(admin, directory):
    name = "coverage"
    params = dict(B7, area="Afar")
    sql = report_sql(name)
    if one(admin, "SELECT to_regclass('monitor.report_series_lookup')") is not None:
        raise AssertionError("use a fresh database before installing report_index.sql")
    admin.execute("ANALYZE monitor.observation")
    admin.execute("ANALYZE monitor.market")
    results = report(admin, name, params)
    for label in ("before", "after"):
        if label == "after":
            admin.execute((ROOT / "sql" / "report_index.sql").read_text())
        plan = "\n".join(row["QUERY PLAN"] for row in
                         admin.execute("EXPLAIN (ANALYZE, BUFFERS, TIMING OFF) " + sql, params))
        (directory / f"plan-{label}.txt").write_text(plan + "\n")
        print(f"EXPLAIN ANALYZE {label}:")
        for line in plan.splitlines():
            if any(word in line for word in ("Scan on observation", "Index Scan", "Join", "Execution Time")):
                print(line)
    assert report(admin, name, params) == results
    print(f"Coverage plan comparison: all {len(results)} result rows identical.")
