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


def run(connection, args):
    command = args.command
    if command == "import":
        return load(connection, args.markets, args.prices)
    if command == "b7":
        return dict(selection=B7, markets={3672: "Chifra", 511: "Abaala"},
                    comparison=report(connection, "compare", B7)[0], b7=report(connection, "b7", B7))
    if command in {"history", "compare", "changes", "coverage"}:
        params = {key: value for key, value in vars(args).items() if key not in {"command", "service"}}
        if args.start > args.end:
            raise ValueError("start must precede or equal end")
        if command == "compare" and args.market == args.other_market:
            raise ValueError("choose two different markets")
        params["flags"] = list(dict.fromkeys(args.flags))
        return dict(selection=params, rows=report(connection, command, params))
    if command == "queue":
        return connection.execute("""
            SELECT * FROM monitor.review_queue
            ORDER BY CASE priority WHEN 'high' THEN 0 ELSE 1 END, opened_at, case_id
        """).fetchall()
    if command == "cases":
        return connection.execute("""
            SELECT * FROM monitor.case_history
            WHERE (%s::bigint IS NULL OR observation_id = %s) ORDER BY case_id
        """, (args.observation, args.observation)).fetchall()
    if command == "file":
        return connection.execute("SELECT * FROM monitor.file_case(%s, %s, %s)",
                                  (args.observation, args.reason, args.priority)).fetchone()
    result = connection.execute("SELECT monitor.resolve_case(%s, %s, %s) AS resolved",
                                (args.case_id, args.decision, args.reason)).fetchone()
    if not result["resolved"]:
        raise ValueError(f"case {args.case_id} was not resolved: it does not exist or already has a decision")
    return result


def main():
    args = parser().parse_args()
    options = {"service": args.service} if args.service else {}
    try:
        with psycopg.connect(**options, row_factory=dict_row) as connection:
            result = run(connection, args)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, default=str, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
