"""Long term: a market that fell 15% or more from its high climbs back over its 200 day average. Hold up to a year.

Patience and a better price, in the spirit of Warren Buffett. He did not make or
review it. To follow what Berkshire Hathaway really reports owning, ask the head
trader to read its latest 13F filing on sec.gov.
"""
from data.bars import average
from strategies import Plan


def signal(bars):
    today, yesterday = bars[-1], bars[-2]
    ma200, ma200_before = average(b.close for b in bars[-200:]), average(b.close for b in bars[-201:-1])
    if not (today.close > ma200 and yesterday.close <= ma200_before):
        return None
    if min(b.close for b in bars[-60:]) > 0.85 * max(b.high for b in bars[-252:]):
        return None
    return Plan(today.close, today.close * 0.85, today.close * 1.45, 252)
