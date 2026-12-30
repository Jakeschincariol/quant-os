"""Breakout: price closes above its 20 day high, on more volume than usual, in an uptrend."""
from data.bars import average, true_range
from strategies import Plan


def signal(bars):
    today, before = bars[-1], bars[-21:-1]
    if today.close <= max(b.high for b in before):
        return None
    if today.volume < 1.2 * average(b.volume for b in before):
        return None
    if today.close < average(b.close for b in bars[-50:]):
        return None
    move = true_range(bars)
    return Plan(today.close, today.close - 2 * move, today.close + 4 * move, 20)
