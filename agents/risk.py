"""Risk agent: sizes the trade, and says no when a limit in limits.json is broken."""
import json
import math
from pathlib import Path

LIMITS = json.loads((Path(__file__).parent / "limits.json").read_text())


def size(symbol, plan):
    """Shares to buy so that hitting the stop loses no more than the risk per trade."""
    by_risk = LIMITS["account"] * LIMITS["risk_per_trade"] / (plan.entry - plan.stop)
    by_cost = LIMITS["account"] * LIMITS["largest_position"] / plan.entry
    shares = min(by_risk, by_cost)
    return math.floor(shares * 1e4) / 1e4 if symbol.endswith("-USD") else math.floor(shares)


def objections(shares, tested, simulated, news, active):
    """Every reason to refuse the trade. An empty list means it can go to you."""
    a, b, no = tested["all"], tested["recent"], []
    if shares <= 0:
        no.append("too expensive for the account at this risk")
    if a["trades"] < LIMITS["fewest_backtest_trades"]:
        no.append(f"only {a['trades']} trades in the backtest")
    if a["average"] <= 0:
        no.append(f"lost money in the backtest ({a['average']:+.2f}R a trade)")
    elif b["trades"] and b["average"] <= 0:
        no.append(f"lost money in the last 3 years ({b['average']:+.2f}R a trade)")
    if simulated["bad_case"] < LIMITS["worst_bad_case"]:
        no.append(f"1 in 20 simulated outcomes is below {simulated['bad_case']:+.2f}R")
    if news and news["call"] == "hold":
        no.append(f"news: {news['note']}")
    if active >= LIMITS["open_trades"]:
        no.append(f"{active} trades are already on")
    return no
