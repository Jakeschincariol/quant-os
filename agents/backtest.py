"""Backtest agent: replays a strategy over every day of history.

    python3 agents/backtest.py TSLA             every strategy
    python3 agents/backtest.py TSLA breakout    one strategy

Results are in R. 1R is what the trade risks, so +2R made twice the risk and -1R hit the stop.
"""
import sys
from collections import namedtuple
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data.bars import average, load
from strategies import LOOKBACK, all_strategies, check

COST = 0.0005  # fee and slippage, each way
Trade = namedtuple("Trade", "opened closed r why")


def leave(bar, stop, target):
    """The exit price if this day ends the trade. A day that touches both counts as the stop."""
    if bar.low <= stop:
        return min(bar.open, stop), "stop"
    if bar.high >= target:
        return max(bar.open, target), "target"
    return None


def play(plan, days):
    """Runs one plan over the days that follow it. Returns (days used, exit, reason, fill) or None if it never fills."""
    if not days or days[0].low > plan.entry:
        return None
    fill = min(days[0].open, plan.entry)
    if fill <= plan.stop:
        return None
    for n, bar in enumerate(days[:plan.days], 1):
        if n == 1:  # the order of prices inside the first day is unknown, so only the stop counts
            out = (plan.stop, "stop") if bar.low <= plan.stop else None
        else:
            out = leave(bar, plan.stop, plan.target)
        if out:
            return (n, *out, fill)
    if len(days) < plan.days:
        return len(days), days[-1].close, "still open", fill
    return plan.days, days[plan.days - 1].close, "time", fill


def in_r(plan, fill, out):
    return (out * (1 - COST) - fill * (1 + COST)) / (plan.entry - plan.stop)


def backtest(strategy, bars):
    trades, i = [], 209
    while i < len(bars) - 1:
        plan = check(strategy, bars[max(0, i + 1 - LOOKBACK):i + 1])
        result = plan and play(plan, bars[i + 1:i + 1 + plan.days])
        if not result:
            i += 1
            continue
        days, out, why, fill = result
        if why != "still open":
            trades.append(Trade(bars[i + 1].date, bars[i + days].date, in_r(plan, fill, out), why))
        i += days
    return trades


def summary(trades):
    if not trades:
        return dict(trades=0, wins=0.0, average=0.0, worst_run=0.0)
    total = peak = worst = 0.0
    for t in trades:
        total += t.r
        peak = max(peak, total)
        worst = min(worst, total - peak)
    return dict(trades=len(trades), wins=sum(t.r > 0 for t in trades) / len(trades),
                average=average(t.r for t in trades), worst_run=worst)


def report(strategy, bars):
    """The full history, and the last three years alone, so an old streak can't hide a dead idea."""
    trades = backtest(strategy, bars)
    since = f"{int(bars[-1].date[:4]) - 3}{bars[-1].date[4:]}"
    return dict(all=summary(trades), recent=summary([t for t in trades if t.opened >= since]))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    symbol, found = sys.argv[1].upper(), all_strategies()
    names = sys.argv[2:] or list(found)
    if set(names) - set(found):
        sys.exit("Strategies: " + ", ".join(found))
    bars = load(symbol)
    print(f"{symbol}, {bars[0].date} to {bars[-1].date}\n")
    print(f"{'strategy':<17}{'trades':>7}{'wins':>7}{'average':>10}{'worst run':>11}{'last 3 years':>20}")
    for name in names:
        r = report(found[name], bars)
        a, b = r["all"], r["recent"]
        print(f"{name:<17}{a['trades']:>7}{a['wins']:>7.0%}{a['average']:>+9.2f}R{a['worst_run']:>+10.1f}R"
              f"{b['average']:>+10.2f}R in {b['trades']}")


if __name__ == "__main__":
    main()
