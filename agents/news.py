"""News agent's notebook. The agent reads the news (see news.md), then writes down its call here.

    python3 agents/news.py TSLA clear "No earnings for 3 weeks, nothing filed"
    python3 agents/news.py NVDA hold  "Earnings tomorrow after the close"

A call counts for the day it was made. "hold" stops the trade before it reaches you.
"""
import json
import sys
from datetime import date
from pathlib import Path

NOTES = Path(__file__).resolve().parent.parent / "approvals" / "news.json"


def notes():
    return json.loads(NOTES.read_text()) if NOTES.exists() else {}


def today(symbol):
    note = notes().get(symbol)
    return note if note and note["day"] == str(date.today()) else None


def main():
    if len(sys.argv) != 4 or sys.argv[2] not in ("clear", "hold"):
        sys.exit(__doc__)
    symbol, call, note = sys.argv[1].upper(), sys.argv[2], sys.argv[3]
    NOTES.write_text(json.dumps({**notes(), symbol: dict(day=str(date.today()), call=call, note=note)}, indent=2))
    print(f"{symbol}: {call}. {note}")


if __name__ == "__main__":
    main()
