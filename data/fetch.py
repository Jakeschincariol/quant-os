"""Downloads 10 years of daily bars for every market in markets.json.

    python3 data/fetch.py              all markets
    python3 data/fetch.py TSLA SPY     only these
    python3 data/fetch.py --check SPY  download and count, save nothing

Prices come from Yahoo Finance's public chart feed, for personal use. They are
adjusted for splits, not for dividends. Today's bar is left out until the market closes.
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data.bars import HERE, Bar, markets

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{}?range=10y&interval=1d"


def parse(payload, now=None):
    """Turns one chart response into finished daily bars."""
    now = now or time.time()
    result = payload["chart"]["result"][0]
    meta, quote = result["meta"], result["indicators"]["quote"][0]
    zone = timezone(timedelta(seconds=meta.get("gmtoffset", 0)))
    day = lambda t: datetime.fromtimestamp(t, zone).strftime("%Y-%m-%d")
    closes_at = meta.get("currentTradingPeriod", {}).get("regular", {}).get("end", 0)
    bars = {}
    for i, t in enumerate(result["timestamp"]):
        row = [quote[k][i] for k in ("open", "high", "low", "close")]
        if None in row or (day(t) == day(now) and now < closes_at):
            continue
        bars[day(t)] = Bar(day(t), *(round(v, 4) for v in row), quote["volume"][i] or 0)
    return [bars[d] for d in sorted(bars)]


def fetch(symbol):
    request = urllib.request.Request(URL.format(symbol), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return parse(json.load(response))


def save(symbol, bars):
    with (HERE / f"{symbol}.csv").open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(Bar._fields)
        out.writerows(bars)


def main():
    args = sys.argv[1:]
    check = "--check" in args
    failed = 0
    for symbol in [a.upper() for a in args if a != "--check"] or markets():
        try:
            bars = fetch(symbol)
        except (urllib.error.URLError, KeyError, TypeError, IndexError, ValueError, OSError) as e:
            failed += 1
            print(f"{symbol:<8} failed: {e}")
            continue
        if not check:
            save(symbol, bars)
        print(f"{symbol:<8} {len(bars):>5,} daily bars   {bars[0].date} to {bars[-1].date}")
        time.sleep(0.4)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
