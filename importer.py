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
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != fields:
        raise ValueError(f"expected CSV columns: {', '.join(fields)}")
    for row in reader:
        yield reader.line_num, row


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
