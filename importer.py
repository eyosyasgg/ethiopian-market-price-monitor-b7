"""Validate the WFP snapshot and append new observations in one transaction."""

import csv
import hashlib
import io
import re
from collections import Counter
from datetime import date
from decimal import Decimal

from psycopg.rows import tuple_row

MARKET_FIELDS = "market_id market countryiso3 admin1 admin2 latitude longitude".split()
PRICE_FIELDS = (
    "date admin1 admin2 market market_id latitude longitude category commodity "
    "commodity_id unit priceflag pricetype currency price usdprice"
).split()
PRICE_KEY = "market_id observed_on commodity_id unit price_type currency"
PRICE_COLUMNS = PRICE_KEY + " price_flag price usd_price"


def read_csv(raw, fields):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    try:
        if reader.fieldnames != fields:
            raise ValueError(f"expected CSV columns: {', '.join(fields)}")
        for row in reader:
            yield reader.line_num, row
    except csv.Error as exc:
        raise ValueError(f"malformed CSV after line {reader.line_num}: {exc}") from exc


def required(value):
    if not value.strip() or "\0" in value:
        raise ValueError("blank or invalid required text")
    return value


def identifier(value):
    number = int(value)
    if not 0 < number <= 2_147_483_647:
        raise ValueError("invalid source ID")
    return number


def numeric(value, low=0, high=None, optional=False):
    if optional and not value.strip():
        return None
    number = Decimal(value)
    if (not number.is_finite() or number < low or (high is not None and number > high)
            or number.adjusted() > 100 or number.as_tuple().exponent < -100):
        raise ValueError(f"invalid numeric value: {value!r}")
    return number


def location(row):
    return (required(row["market"]),
            *(required(row[field]) if row[field].strip() else None for field in ("admin1", "admin2")),
            numeric(row["latitude"], -90, 90, optional=True),
            numeric(row["longitude"], -180, 180, optional=True))


def require_well_formed(row):
    if None in row or any(value is None for value in row.values()):
        raise ValueError("wrong number of CSV fields")


def load(connection, markets_path, prices_path):
    if markets_path.name == prices_path.name:
        raise ValueError("the two CSV filenames must differ")
    market_bytes, price_bytes = markets_path.read_bytes(), prices_path.read_bytes()
    new_markets, new_commodities, rejected = [], {}, []
    seen_markets, seen_prices = set(), set()
    counts = Counter()
    errors = (ValueError, ArithmeticError)

    with connection.transaction(), connection.cursor(row_factory=tuple_row) as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
        cur.execute("SELECT pg_advisory_xact_lock(643845, 7)")
        cur.execute("SELECT market_id, country_code, name, admin1, admin2, latitude, longitude FROM monitor.market")
        markets = {market_id: tuple(metadata) for market_id, *metadata in cur}
        cur.execute("SELECT commodity_id, name, category FROM monitor.commodity")
        commodities = {commodity_id: (name, category) for commodity_id, name, category in cur}

        for line, row in read_csv(market_bytes, MARKET_FIELDS):
            try:
                require_well_formed(row)
                market_id = identifier(row["market_id"])
                metadata = (row["countryiso3"], *location(row))
                if metadata[0] != "ETH":
                    raise ValueError("country must be ETH")
                if market_id in seen_markets:
                    raise ValueError("duplicate market ID in input")
                if market_id in markets and markets[market_id] != metadata:
                    raise ValueError("market metadata differs from stored source record")
                seen_markets.add(market_id)
                if market_id in markets:
                    counts["unchanged"] += 1
                else:
                    markets[market_id] = metadata
                    new_markets.append((market_id, *metadata))
            except errors as exc:
                rejected.append((markets_path.name, line, str(exc)))

        cur.executemany(
            """INSERT INTO monitor.market
               (market_id, country_code, name, admin1, admin2, latitude, longitude)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""", new_markets
        )
        cur.execute(
            """CREATE TEMP TABLE price_stage (
                   line_number integer, market_id integer, observed_on date, commodity_id integer,
                   unit text, price_type text, currency text, price_flag text, price numeric, usd_price numeric
               ) ON COMMIT DROP"""
        )
        with cur.copy("COPY price_stage FROM STDIN") as copy:
            for line, row in read_csv(price_bytes, PRICE_FIELDS):
                try:
                    require_well_formed(row)
                    market_id = identifier(row["market_id"])
                    if market_id not in markets:
                        raise ValueError("unknown market ID")
                    if location(row) != markets[market_id][1:]:
                        raise ValueError("price-row location differs from market directory")
                    observed_on = date.fromisoformat(row["date"])
                    commodity_id = identifier(row["commodity_id"])
                    commodity = (required(row["commodity"]), required(row["category"]))
                    if commodity_id in commodities and commodities[commodity_id] != commodity:
                        raise ValueError("commodity ID has conflicting name or category")
                    if row["pricetype"] not in ("Retail", "Wholesale"):
                        raise ValueError("invalid price type")
                    if not re.fullmatch("[A-Z]{3}", row["currency"]):
                        raise ValueError("invalid currency code")
                    key = (market_id, observed_on, commodity_id, required(row["unit"]),
                           row["pricetype"], row["currency"])
                    value = (required(row["priceflag"]), numeric(row["price"]),
                             numeric(row["usdprice"], optional=True))
                    if key in seen_prices:
                        raise ValueError("duplicate observation key in input")
                    seen_prices.add(key)
                    if commodity_id not in commodities:
                        commodities[commodity_id] = commodity
                        new_commodities[commodity_id] = commodity
                    copy.write_row((line, *key, *value))
                except errors as exc:
                    rejected.append((prices_path.name, line, str(exc)))

        cur.executemany(
            "INSERT INTO monitor.commodity (commodity_id, name, category) VALUES (%s, %s, %s)",
            [(commodity_id, *metadata) for commodity_id, metadata in new_commodities.items()],
        )
        cur.execute(f"""
            SELECT s.line_number, (s.price_flag, s.price, s.usd_price)
                IS NOT DISTINCT FROM (o.price_flag, o.price, o.usd_price) AS unchanged
            FROM price_stage s JOIN monitor.observation o USING ({PRICE_KEY.replace(' ', ', ')})
        """)
        for line, unchanged in cur:
            if unchanged:
                counts["unchanged"] += 1
            else:
                rejected.append((prices_path.name, line, "observation differs from stored source record"))
        columns = PRICE_COLUMNS.replace(" ", ", ")
        cur.execute(f"""
            INSERT INTO monitor.observation ({columns})
            SELECT {columns} FROM price_stage ORDER BY line_number
            ON CONFLICT ({PRICE_KEY.replace(' ', ', ')}) DO NOTHING
        """)
        loaded = cur.rowcount
        cur.execute("""
            INSERT INTO monitor.import_run
                (market_sha256, price_sha256, markets_loaded, observations_loaded, unchanged, rejected)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING run_id
        """, (hashlib.sha256(market_bytes).hexdigest(), hashlib.sha256(price_bytes).hexdigest(),
              len(new_markets), loaded, counts["unchanged"], len(rejected)))
        run_id = cur.fetchone()[0]
        cur.executemany(
            """INSERT INTO monitor.import_rejection (run_id, filename, line_number, reason)
               VALUES (%s, %s, %s, %s)""",
            [(run_id, *entry) for entry in rejected],
        )
        cur.execute("SELECT monitor.refresh_summary()")

    return dict(run_id=run_id, markets_loaded=len(new_markets), observations_loaded=loaded,
                unchanged=counts["unchanged"], rejected=len(rejected), rejection_details=[
                    dict(filename=filename, line=line, reason=reason)
                    for filename, line, reason in sorted(rejected)
                ])
