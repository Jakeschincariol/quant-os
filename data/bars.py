"""Reads the daily bars that fetch.py saved. One bar is one trading day."""
import csv
import json
from collections import namedtuple
from pathlib import Path

HERE = Path(__file__).parent
Bar = namedtuple("Bar", "date open high low close volume")


def markets():
    """Every symbol in markets.json, as {symbol: desk}."""
    desks = json.loads((HERE / "markets.json").read_text())
    return {s: desk for desk, symbols in desks.items() for s in symbols}


def load(symbol):
    path = HERE / f"{symbol}.csv"
    if not path.exists():
        raise SystemExit(f"No prices for {symbol} yet. Run: python3 data/fetch.py {symbol}")
    with path.open() as f:
        return [Bar(r["date"], *(float(r[k]) for k in Bar._fields[1:])) for r in csv.DictReader(f)]


def average(values):
    values = list(values)
    return sum(values) / len(values)


def true_range(bars, n=14):
    """Average true range: how far this market usually moves in a day."""
    return average(max(b.high, a.close) - min(b.low, a.close) for a, b in zip(bars[-n - 1:-1], bars[-n:]))
