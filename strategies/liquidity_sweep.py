"""Liquidity sweep: price dips under an old low, snaps back and leaves a gap. Buy the return to the gap.

The kind of setup TJR teaches (liquidity, then a fair value gap), written as fixed
rules on daily bars. It is our reading of the idea. He did not make or review it.
"""
from strategies import Plan


def signal(bars):
    today, end = bars[-1], len(bars) - 1
    for i in range(end - 10, end - 2):
        old_low = min(b.low for b in bars[i - 20:i])
        if not (bars[i].low < old_low < bars[i].close):
            continue
        stop, target = bars[i].low, max(b.high for b in bars[i - 20:i])
        if min(b.low for b in bars[i + 1:]) <= stop:
            continue
        for j in range(i + 1, end - 1):
            bottom, top = bars[j - 1].high, bars[j + 1].low
            untouched = all(b.low > top for b in bars[j + 2:end])
            if top > bottom and untouched and today.low <= top and today.close > bottom:
                return Plan(today.close, stop, target, 20)
    return None
