from datetime import date

from support import one
from monitor import B7, report


def verify_reports(analyst):
    results = report(analyst, "b7", B7)
    assert [(str(r["month"]), r["breakout_market_id"]) for r in results] == [
        ("2025-08-01", 3672), ("2025-11-01", 511)]
    assert [(r["first_price"], r["first_high"], r["second_price"], r["second_high"]) for r in results] == [
        (12000, 10000, 11000, 11000), (10500, 12000, 12000, 11000)]
    assert all(len(r["evidence"]) == 4 for r in results)
    comparison = report(analyst, "compare", B7)[0]
    assert comparison["matched_months"] == 11
    assert comparison["excluded_months"] == [date(2025, 4, 1)]
    assert comparison["comparisons"][0]["difference"] == -500
    history = report(analyst, "history", B7)
    assert len(history) == 12 and history[3]["price"] is None
    changes = report(analyst, "changes", dict(B7, threshold=500))
    assert all(r["month"] != date(2025, 5, 1) for r in changes)
    coverage = report(analyst, "coverage", dict(B7, area="Afar", flags=["actual", "aggregate"]))
    assert {r["market_id"]: r["months_with_price"] for r in coverage}[3672] == 11
    assert any(r["months_with_price"] == 0 and r["by_flag"] == {"actual": 0, "aggregate": 0}
               for r in coverage)
    assert one(analyst, "SELECT sum(observations) FROM monitor.monthly_summary") == 66125
    print("Reports: 12 history months, 11 matched, April excluded; no change across April; zero-coverage markets retained.")
    print("B7: August 2025 / Chifra; November 2025 / Abaala. August tie at Abaala does not count.")
    return (results[0]["evidence"][-1]["first_ids"][0],
            results[1]["evidence"][-1]["second_ids"][0],
            results[0]["evidence"][-2]["first_ids"][0])


def verify_fixtures(admin):
    params = dict(B7, start=date(2025, 1, 1), end=date(2025, 4, 1),
                  market=990001, other_market=990002, commodity=990001)
    with admin.transaction(force_rollback=True):
        admin.execute("""
            INSERT INTO monitor.market (market_id, name, country_code)
            VALUES (990001, '[TEST] Market A', 'ETH'), (990002, '[TEST] Market B', 'ETH')
        """)
        admin.execute("INSERT INTO monitor.commodity VALUES (990001, '[TEST] Flour', '[TEST] Category')")
        with admin.cursor() as cur:
            cur.executemany("""
                INSERT INTO monitor.observation
                    (market_id, observed_on, commodity_id, unit, price_type, currency, price_flag, price)
                VALUES (%s, %s, 990001, '100 KG', 'Retail', 'ETB', 'actual', %s)
            """, [(market, date(2025, month, 15), price)
                  for market, last in [(990001, 11), (990002, 10)]
                  for month, price in enumerate([10, 10, 10, last], start=1)])
        assert len(report(admin, "b7", params)) == 1
        admin.execute("UPDATE monitor.observation SET price = 11 WHERE market_id = 990002 AND observed_on = '2025-04-15'")
        assert report(admin, "b7", params) == []  # both markets break out
        admin.execute("UPDATE monitor.observation SET price = 10 WHERE market_id = 990002 AND observed_on = '2025-04-15'")
        admin.execute("DELETE FROM monitor.observation WHERE market_id = 990002 AND observed_on = '2025-02-15'")
        assert report(admin, "b7", params) == []  # one missing leg invalidates the four-month window
    assert one(admin, "SELECT count(*) FROM monitor.observation WHERE commodity_id = 990001") == 0
    print("B7 fixtures: strict tie, two breakouts, and an added missing month checked; synthetic rows rolled back.")
