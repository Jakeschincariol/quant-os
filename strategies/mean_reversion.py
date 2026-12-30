"""Mean reversion: an uptrend drops far below its 20 day average. The target is the average."""
from statistics import pstdev

from data.bars import average, true_range
from strategies import Plan


def signal(bars):
    today, closes = bars[-1], [b.close for b in bars[-20:]]
    ma20 = average(closes)
    if today.close < average(b.close for b in bars[-200:]) or today.close > ma20 - 2 * pstdev(closes):
        return None
    return Plan(today.close, today.close - 2.5 * true_range(bars), ma20, 10)
