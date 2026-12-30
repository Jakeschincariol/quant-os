"""Plays one trade forward 10,000 times before you risk anything on it.

    python3 simulator/simulate.py TSLA 393.50 370 440 20
                                  symbol entry stop target days

Every future is stitched together from five day pieces of this market's own last two
years, so it moves the way this market moves, gaps included. The average drift is
taken out: the simulator never assumes that price goes up because it did before.
"""
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agents.backtest import in_r
from data.bars import average, load
from strategies import Plan

OUTCOMES, HISTORY, PIECE = 10_000, 500, 5


def simulate(plan, bars, outcomes=OUTCOMES, seed=1):
    bars = bars[-HISTORY - 1:]
    drift = (bars[-1].close / bars[0].close) ** (1 / (len(bars) - 1))
    moves = [tuple(p / a.close / drift for p in (b.open, b.high, b.low, b.close)) for a, b in zip(bars, bars[1:])]
    pick, last = random.Random(seed).randrange, len(moves) - PIECE + 1
    results, targets, stops = [], 0, 0
    for _ in range(outcomes):
        price, day, exit_price = plan.entry, 0, None
        while day < plan.days and exit_price is None:
            start = pick(last)
            for o, h, l, c in moves[start:start + min(PIECE, plan.days - day)]:
                day += 1
                if price * l <= plan.stop:
                    exit_price, stops = min(price * o, plan.stop), stops + 1
                    break
                if price * h >= plan.target:
                    exit_price, targets = max(price * o, plan.target), targets + 1
                    break
                price *= c
        results.append(in_r(plan, plan.entry, price if exit_price is None else exit_price))
    results.sort()
    return dict(outcomes=outcomes, target=targets / outcomes, stop=stops / outcomes,
                time=1 - (targets + stops) / outcomes, average=average(results),
                bad_case=results[outcomes // 20], worst=results[0])


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    plan = Plan(*map(float, sys.argv[2:5]), int(sys.argv[5]))
    if not plan.stop < plan.entry < plan.target:
        sys.exit("The stop has to be below the entry, and the target above it.")
    s = simulate(plan, load(sys.argv[1].upper()))
    print(f"{s['outcomes']:,} outcomes for {sys.argv[1].upper()}")
    print(f"  hit the target     {s['target']:.0%}")
    print(f"  hit the stop       {s['stop']:.0%}")
    print(f"  ran out of time    {s['time']:.0%}")
    print(f"  average result     {s['average']:+.2f}R")
    print(f"  1 in 20 is below   {s['bad_case']:+.2f}R")
    print(f"  worst of them all  {s['worst']:+.2f}R")


if __name__ == "__main__":
    main()
