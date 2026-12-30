"""Execution agent: works the orders you approved, on paper.

    python3 agents/execute.py

There is no broker in this repo. Orders fill against the daily bars that come in after
your approval, so run data/fetch.py first to bring them up to date.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agents.backtest import in_r, play
from approvals import tickets
from data.bars import load
from strategies import Plan


def work(ticket, bars):
    """The ticket with its status brought up to date."""
    if not ticket.get("approved_at") or ticket.get("seal") != tickets.seal(ticket):
        return {**ticket, "status": "blocked"}
    start = max(ticket["date"], ticket["approved_at"][:10])
    days = [b for b in bars if b.date > start][:ticket["days"]]
    if not days:
        return {**ticket, "status": "working"}
    plan = Plan(ticket["entry"], ticket["stop"], ticket["target"], ticket["days"])
    result = play(plan, days)
    if not result:
        return {**ticket, "status": "not filled"}
    used, price, why, fill = result
    done = why != "still open"
    return {**ticket, "status": "closed" if done else "open", "filled_at": fill, "filled_on": days[0].date,
            "price": price, "why": why, "result": round(in_r(plan, fill, price), 2),
            **({"closed_on": days[used - 1].date} if done else {})}


def main():
    active = tickets.every(*tickets.ACTIVE)
    if not active:
        print("No approved orders. Approve one with: python3 approvals/approve.py")
    for t in active:
        t = work(t, load(t["symbol"]))
        tickets.save(t)
        line = f"{t['symbol']:<8} {t['shares']:g} shares, {t['status']}"
        if t["status"] == "blocked":
            line += ": this order is not the one you approved"
        elif t["status"] in ("open", "closed"):
            line += f": in at {t['filled_at']:,.2f}, {'out' if t['status'] == 'closed' else 'now'} at {t['price']:,.2f} ({t['why']}, {t['result']:+.2f}R)"
        print(line)


if __name__ == "__main__":
    main()
