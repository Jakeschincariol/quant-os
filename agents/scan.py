"""Scanning agent: finds the markets that have a setup today.

    python3 agents/scan.py              every market
    python3 agents/scan.py TSLA SPY     only these
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data.bars import load, markets
from strategies import all_strategies, check


def scan(symbols, on=None):
    """Setups on the latest day, or on a past day, seeing only what was known then."""
    found = []
    for symbol in symbols:
        bars = [b for b in load(symbol) if not on or b.date <= on]
        if on and (not bars or bars[-1].date != on):
            continue
        for name, strategy in all_strategies().items():
            plan = check(strategy, bars)
            if plan:
                found.append((symbol, name, plan, bars))
    return found


def main():
    symbols = [a.upper() for a in sys.argv[1:]] or list(markets())
    found = scan(symbols)
    for symbol, name, p, bars in found:
        print(f"{symbol:<8} {name:<16} entry {p.entry:,.2f}  stop {p.stop:,.2f}  target {p.target:,.2f}  ({bars[-1].date})")
    print(f"{len(found)} setups in {len(symbols)} markets")


if __name__ == "__main__":
    main()
