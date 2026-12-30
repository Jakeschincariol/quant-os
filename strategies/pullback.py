"""Pullback: an uptrend dips to its 20 day average, then turns back up."""
from data.bars import average
from strategies import Plan


def signal(bars):
    today = bars[-1]
    ma20, ma50, ma200 = (average(b.close for b in bars[-n:]) for n in (20, 50, 200))
    if not today.close > ma20 > ma50 > ma200:
        return None
    if min(b.low for b in bars[-6:-1]) > ma20 or today.close <= bars[-2].high:
        return None
    stop = min(b.low for b in bars[-6:])
    return Plan(today.close, stop, today.close + 2 * (today.close - stop), 20)
