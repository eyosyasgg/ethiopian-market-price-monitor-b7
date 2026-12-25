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
