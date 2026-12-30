"""Checks that the desk is honest. Uses made-up prices, so it runs before any download.

    python3 agents/check.py
"""
import random
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from agents import execute, risk
from agents.backtest import backtest, play
from approvals import tickets
from data.bars import Bar
from data.fetch import parse
from simulator.simulate import simulate
from strategies import Plan, all_strategies


def market(seed, n=1500):
    """A made-up market with ordinary daily moves."""
    r, price, bars = random.Random(seed), 100.0, []
    for i in range(n):
        o = price * (1 + r.gauss(0, .004))
        c = o * (1 + r.gauss(.0006, .016))
        h, l = max(o, c) * (1 + abs(r.gauss(0, .006))), min(o, c) * (1 - abs(r.gauss(0, .006)))
        bars.append(Bar(str(date(2019, 1, 1) + timedelta(i)), o, h, l, c, r.uniform(.5, 2) * 1e6))
        price = c
    return bars


def bar(day, o, h, l, c):
    return Bar(f"2026-01-{day:02d}", o, h, l, c, 1)


def no_strategy_sees_the_future():
    """Triple every price in the last 200 days. Trades that closed before then must not change."""
    for name, s in all_strategies().items():
        found = 0
        for seed in range(12):
            bars = market(seed)
            cut = len(bars) - 200
            changed = bars[:cut] + [Bar(b.date, *(v * 3 for v in b[1:5]), b.volume) for b in bars[cut:]]
            before = [[t for t in backtest(s, b) if t.closed < bars[cut].date] for b in (bars, changed)]
            assert before[0] == before[1], f"{name} changes its past when the future changes"
            found += len(before[0])
        print(f"    {name}: {found} trades compared")


def fills_are_fair():
    plan = Plan(100, 95, 110, 5)
    assert play(plan, [bar(1, 102, 104, 101, 103)]) is None, "filled above its limit"
    assert play(plan, [bar(1, 100, 101, 99, 100), bar(2, 100, 111, 94, 105)])[1:3] == (95, "stop"), "took the better exit"
    assert play(plan, [bar(1, 100, 101, 99, 100), bar(2, 90, 92, 89, 91)])[1:3] == (90, "stop"), "ignored a gap past the stop"
    assert play(plan, [bar(1, 98, 112, 97, 111), bar(2, 111, 112, 110, 111)])[0] == 2, "took a target on the entry day"


def simulator_runs_every_outcome():
    bars = market(4)
    p = bars[-1].close
    s = simulate(Plan(p, p * .95, p * 1.1, 20), bars)
    assert s["outcomes"] == 10_000 and abs(s["target"] + s["stop"] + s["time"] - 1) < 1e-9
    assert -.15 < s["average"] < .05, "the simulator found free money"


def risk_keeps_its_limits():
    plan = Plan(100, 95, 110, 5)
    shares = risk.size("TEST", plan)
    assert shares * 5 <= risk.LIMITS["account"] * risk.LIMITS["risk_per_trade"]
    assert shares * 100 <= risk.LIMITS["account"] * risk.LIMITS["largest_position"]
    good = dict(all=dict(trades=50, average=.3), recent=dict(trades=9, average=.2))
    calm = dict(bad_case=-1.1)
    assert risk.objections(shares, good, calm, None, 0) == []
    assert risk.objections(shares, good, calm, dict(call="hold", note="earnings"), 0)
    assert risk.objections(shares, good, calm, None, risk.LIMITS["open_trades"])


def nothing_runs_without_you():
    t = dict(symbol="TEST", strategy="breakout", date="2026-01-01", shares=10, entry=100, stop=95, target=110, days=5,
             status="approved")
    later = [bar(3, 100, 101, 99, 100)]
    assert execute.work(t, later)["status"] == "blocked", "ran without an approval"
    t.update(approved_at="2026-01-02T09:00:00", seal=tickets.seal(t))
    assert execute.work(t, later)["status"] == "open"
    assert execute.work({**t, "shares": 1000}, later)["status"] == "blocked", "ran an order that was changed after approval"
    assert execute.work(t, [bar(2, 100, 101, 99, 100)])["status"] == "working", "filled on a price from before the approval"
    with tempfile.TemporaryFile() as nobody:
        run = subprocess.run([sys.executable, str(ROOT / "approvals" / "approve.py")], stdin=nobody, capture_output=True, text=True)
    assert run.returncode and "need you" in run.stderr, "approved without a person"


def unfinished_days_are_dropped():
    quote = {k: [1, 2] for k in ("open", "high", "low", "close", "volume")}
    meta = dict(gmtoffset=0, currentTradingPeriod=dict(regular=dict(end=86400 + 72000)))
    payload = dict(chart=dict(result=[dict(meta=meta, timestamp=[50000, 86400 + 50000], indicators=dict(quote=[quote]))]))
    assert len(parse(payload, now=86400 + 60000)) == 1 and len(parse(payload, now=86400 + 73000)) == 2


if __name__ == "__main__":
    for test in (no_strategy_sees_the_future, fills_are_fair, simulator_runs_every_outcome, risk_keeps_its_limits,
                 nothing_runs_without_you, unfinished_days_are_dropped):
        test()
        print("ok  " + test.__name__.replace("_", " "))
