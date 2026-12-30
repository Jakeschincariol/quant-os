"""Every .py file in this folder is a strategy. Drop a new one in and it is picked up.

A strategy is one function:

    def signal(bars):       # the last 300 daily bars, oldest first, today last
        return Plan(entry, stop, target, days)   or None

It never sees tomorrow. Entry is a limit price that is good for the next day.
"""
import importlib
from collections import namedtuple
from pathlib import Path

Plan = namedtuple("Plan", "entry stop target days")
LOOKBACK = 300


def all_strategies():
    names = sorted(p.stem for p in Path(__file__).parent.glob("*.py") if not p.stem.startswith("_"))
    return {n: importlib.import_module(f"strategies.{n}") for n in names}


def check(strategy, bars):
    """Today's plan, or None. Plans that make no sense are thrown out."""
    if len(bars) < 210:
        return None
    p = strategy.signal(bars[-LOOKBACK:])
    return p if p and 0 < p.stop < p.entry < p.target else None
