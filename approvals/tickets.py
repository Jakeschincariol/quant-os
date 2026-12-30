"""Trade tickets. A ticket is one proposed trade, and it waits here until you decide."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
ORDER = ("symbol", "strategy", "date", "shares", "entry", "stop", "target", "days")
ACTIVE = ("approved", "working", "open")


def seal(ticket):
    """A fingerprint of the exact order. Change one number after approval and it stops matching."""
    return hashlib.sha256(json.dumps([ticket[k] for k in ORDER]).encode()).hexdigest()


def path(ticket):
    return HERE / f"{ticket['date']}-{ticket['symbol']}-{ticket['strategy']}.json"


def save(ticket):
    path(ticket).write_text(json.dumps(ticket, indent=2))


def every(*status):
    found = [json.loads(p.read_text()) for p in sorted(HERE.glob("20*.json"))]
    return [t for t in found if not status or t["status"] in status]


def show(t):
    s, a, b = t["simulated"], t["tested"]["all"], t["tested"]["recent"]
    news = f"{t['news']['call']}. {t['news']['note']}" if t["news"] else "not checked today"
    return "\n".join([
        f"Buy {t['symbol']}   {t['shares']:g} shares at {t['entry']:,.2f}",
        f"  stop {t['stop']:,.2f}   target {t['target']:,.2f}   up to {t['days']} days   {t['strategy']}",
        f"  at risk     {t['shares'] * (t['entry'] - t['stop']):,.2f} if the stop is hit, more if price gaps past it",
        f"  backtest    {a['trades']} trades, {a['wins']:.0%} won, {a['average']:+.2f}R each. Last 3 years: {b['average']:+.2f}R in {b['trades']}",
        f"  simulated   {s['outcomes']:,} outcomes: {s['target']:.0%} target, {s['stop']:.0%} stop, {s['time']:.0%} out of time",
        f"  news        {news}",
    ])
