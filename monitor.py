"""Command line interface for the Ethiopian Market Price Monitor."""

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from importer import load

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "sql" / "reports"
B7 = dict(start=date(2025, 1, 1), end=date(2025, 12, 1), commodity=58,
          market=3672, other_market=511, unit="100 KG", price_type="Retail",
          currency="ETB", flags=["actual"])


def month(value):
    try:
        if len(value) != 7:
            raise ValueError
        return date.fromisoformat(value + "-01")
    except ValueError:
        raise argparse.ArgumentTypeError("enter a month as YYYY-MM") from None


def threshold(value):
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("enter a positive finite amount") from None
    if not number.is_finite() or number <= 0:
        raise argparse.ArgumentTypeError("enter a positive finite amount")
    return number


def report_sql(report):
    return (REPORTS / "calendar.sql").read_text() + (REPORTS / f"{report}.sql").read_text()


def report(connection, name, params):
    return connection.execute(report_sql(name), params).fetchall()


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--service", help="libpq connection service name (otherwise use PG* settings)")
    commands = cli.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("import", help="load and validate the two CSVs")
    ingest.add_argument("--markets", type=Path, default=ROOT / "wfp_markets_eth.csv")
    ingest.add_argument("--prices", type=Path, default=ROOT / "wfp_food_prices_eth.csv")
    for name in ("history", "compare", "changes", "coverage"):
        command = commands.add_parser(name)
        command.add_argument("--start", type=month, required=True)
        command.add_argument("--end", type=month, required=True)
        command.add_argument("--commodity", type=int, required=True)
        command.add_argument("--unit", required=True)
        command.add_argument("--price-type", choices=("Retail", "Wholesale"), required=True)
        command.add_argument("--currency", required=True)
        command.add_argument("--flags", nargs="+", required=True, help="list of exact source flags")
        if name == "coverage":
            command.add_argument("--area", help="exact admin1 name, or omit for all markets")
        else:
            command.add_argument("--market", type=int, required=True)
        if name == "compare":
            command.add_argument("--other-market", type=int, required=True)
        if name == "changes":
            command.add_argument("--threshold", type=threshold, required=True)
    commands.add_parser("b7", help="run the assigned market comparison and its B7 extension")
    commands.add_parser("queue", help="list open cases by priority and age")
    history = commands.add_parser("cases", help="show persisted case status and decision history")
    history.add_argument("--observation", type=int)
    filing = commands.add_parser("file", help="open or find the current case on an observation")
    filing.add_argument("observation", type=int)
    filing.add_argument("--priority", choices=("normal", "high"), required=True)
    filing.add_argument("--reason", required=True)
    resolution = commands.add_parser("resolve", help="record a final decision")
    resolution.add_argument("case_id", type=int)
    resolution.add_argument("--decision", choices=("Keep", "Follow up", "Insufficient evidence"), required=True)
    resolution.add_argument("--reason", required=True)
    return cli
