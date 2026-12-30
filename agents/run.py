"""Runs the whole desk: scan, news, backtest, simulate, risk, then a ticket for you.

    python3 agents/run.py              every market
    python3 agents/run.py TSLA SPY     only these
    python3 agents/run.py --on 2025-05-12    replay a past day, nothing is saved
"""
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agents import news, risk
from agents.backtest import report
from agents.scan import scan
from approvals import tickets
from data.bars import markets
from simulator.simulate import simulate
from strategies import all_strategies


def main():
    args, on = sys.argv[1:], None
    if "--on" in args:
        i = args.index("--on")
        if len(args) < i + 2:
            sys.exit("Which day? For example: --on 2025-05-12")
        on = str(date.fromisoformat(args[i + 1]))
        del args[i:i + 2]
    symbols = [a.upper() for a in args] or list(markets())
    found = scan(symbols, on)
    print(f"Scanned {len(symbols)} markets with {len(all_strategies())} strategies{' on ' + on if on else ''}: {len(found)} setups\n")
    for symbol, name, plan, bars in found:
        age = (date.today() - date.fromisoformat(bars[-1].date)).days
        if age > 5 and not on:
            print(f"{symbol} {name}: skipped, prices are {age} days old. Run: python3 data/fetch.py\n")
            continue
        ticket = dict(symbol=symbol, strategy=name, date=bars[-1].date, shares=risk.size(symbol, plan),
                      entry=round(plan.entry, 4), stop=round(plan.stop, 4), target=round(plan.target, 4), days=plan.days,
                      tested=report(all_strategies()[name], bars), simulated=simulate(plan, bars),
                      news=None if on else news.today(symbol), status="waiting")
        old = None if on else next((t for t in tickets.every() if tickets.path(t) == tickets.path(ticket)), None)
        if old and old["status"] not in ("waiting", "refused"):
            print(f"{symbol} {name}: already {old['status']}\n")
            continue
        no = risk.objections(ticket["shares"], ticket["tested"], ticket["simulated"], ticket["news"],
                             0 if on else len(tickets.every(*tickets.ACTIVE)))
        if no:
            if not on:
                tickets.save({**ticket, "status": "refused", "reasons": no})
            print(f"{symbol} {name}: risk said no\n" + "".join(f"  {r}\n" for r in no))
            continue
        if not on:
            tickets.save(ticket)
        print(tickets.show(ticket) + ("\n  replay only, not saved\n" if on else "\n  waiting for you\n"))
    if on:
        return
    n = len(tickets.every("waiting"))
    print(f"{n} waiting for your approval" + (": python3 approvals/approve.py" if n else ""))


if __name__ == "__main__":
    main()
