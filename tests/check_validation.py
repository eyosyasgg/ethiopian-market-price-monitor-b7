"""Eman's handoff checks. Run on an imported, disposable database as an administrator.

Every load happens inside a transaction that is rolled back.
"""
import csv
import hashlib
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from psycopg.errors import RaiseException

from support import ROOT, connect, one, snapshot
from importer import MARKET_FIELDS, PRICE_FIELDS, load

MARKETS, PRICES = ROOT / "wfp_markets_eth.csv", ROOT / "wfp_food_prices_eth.csv"


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


@contextmanager
def rolled_back(db):
    with db.transaction(force_rollback=True):
        db.execute("SET LOCAL ROLE demo_importer")
        yield


def write(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        writer.writerows(rows)
    return path


def main():
    base = read(PRICES)[0]
    new = dict(base, date="2031-01-15")  # not in the snapshot

    def price(**changes):
        row = dict(new, **changes)
        return [row[field] for field in PRICE_FIELDS]

    with connect(autocommit=True) as db, TemporaryDirectory() as work:
        work = Path(work)
        before = snapshot(db)

        def sample(*rows, header=PRICE_FIELDS):
            return write(work / "sample.csv", header, rows)

        def rejects(name, row, reason):
            with rolled_back(db):
                result = load(db, MARKETS, sample(row))
                details = result["rejection_details"]
                assert result["observations_loaded"] == 0 and len(details) == 1, (name, result)
                assert details[0]["line"] == 2 and reason in details[0]["reason"], (name, details)
                print(f"PASS {name}: line 2, {details[0]['reason']}")

        with rolled_back(db):
            result = load(db, MARKETS, sample(price(priceflag="actual,aggregate", usdprice="")))
            assert result["observations_loaded"] == 1 and result["rejected"] == 0, result
            stored = db.execute("SELECT price_flag, usd_price FROM monitor.observation "
                                "WHERE observed_on = '2031-01-15'").fetchone()
            assert stored == {"price_flag": "actual,aggregate", "usd_price": None}, stored
        print("PASS valid row, quoted comma in flag, blank usdprice")

        market = dict(market_id="999999", market="Test market", countryiso3="ETH",
                      admin1="", admin2="", latitude="", longitude="")
        with rolled_back(db):
            path = write(work / "markets.csv", MARKET_FIELDS, [[market[f] for f in MARKET_FIELDS]])
            result = load(db, path, sample())
            assert result["markets_loaded"] == 1 and result["rejected"] == 0, result
        print("PASS blank admin and coordinates on a new market")

        rejects("negative price", price(price="-1"), "invalid numeric value")
        rejects("unknown market", price(market_id="999999"), "unknown market ID")
        rejects("too few fields", price()[:-1], "wrong number of CSV fields")
        rejects("too many fields", price() + ["extra"], "wrong number of CSV fields")
        rejects("changed stored price", price(date=base["date"], price="123456"), "differs from stored")

        for name, path in (
            ("malformed header", sample(price(), header=["wrong"] + PRICE_FIELDS[1:])),
            ("unclosed quote", work / "broken.csv"),
        ):
            if name == "unclosed quote":
                lines = sample(price(), price(date="2031-02-15")).read_text().splitlines()
                path.write_text("\n".join((lines[0], '"' + lines[1], lines[2])) + "\n")
            with rolled_back(db):
                try:
                    result = load(db, MARKETS, path)
                except ValueError as exc:
                    print(f"PASS {name}: import refused, {exc}")
                else:
                    raise AssertionError(f"{name} was accepted: {result}")

        with db.transaction(force_rollback=True):
            db.execute("""CREATE OR REPLACE FUNCTION monitor.refresh_summary() RETURNS void
                          LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS
                          $$ BEGIN RAISE EXCEPTION 'forced failure'; END $$""")
            db.execute("SET LOCAL ROLE demo_importer")
            try:
                load(db, MARKETS, sample(price()))
            except RaiseException:
                pass
            else:
                raise AssertionError("forced failure did not fire")
            db.execute("RESET ROLE")
            assert snapshot(db) == before
        print("PASS failure at the last step leaves no rows, run record or rejections")

        hashes = db.execute("SELECT market_sha256, price_sha256 FROM monitor.import_run "
                            "ORDER BY run_id LIMIT 1").fetchone()
        assert list(hashes.values()) == [hashlib.sha256(p.read_bytes()).hexdigest() for p in (MARKETS, PRICES)]
        stored = {r["price_flag"]: r["n"] for r in db.execute(
            "SELECT price_flag, count(*) AS n FROM monitor.observation GROUP BY price_flag")}
        assert stored == Counter(r["priceflag"] for r in read(PRICES)), stored
        print(f"PASS both file hashes and flag counts match the snapshot: {stored}")
        assert snapshot(db) == before


if __name__ == "__main__":
    main()
