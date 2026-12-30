# Quant OS

An AI trading desk that runs in Claude Code. A team of agents scans every market, reads the
news, tests the idea on 10 years of prices, plays it forward 10,000 times and checks the risk.
Then it stops and waits for you. All trades are on paper.

## Start here

You need [Claude Code](https://claude.com/claude-code) and Python 3.9 or newer. There is nothing else to install.

1. Click **Code**, then **Download ZIP**, and unzip it. Or clone it.
2. Get the prices, which takes under a minute:

   ```bash
   python3 data/fetch.py
   ```

3. Open the folder in Claude Code and say **"run the morning scan"**. You are now talking to the head trader.
4. When a trade is waiting, open your own terminal and decide:

   ```bash
   python3 approvals/approve.py
   ```

Many days have no setup. To watch the desk work anyway, replay a day that had several:

```bash
python3 agents/run.py --on 2024-11-06
```

## What is inside

| Folder | |
|---|---|
| `agents` | scan, news, backtest, risk, execute, and the head trader they report to |
| `data` | 10 years of daily bars for 15 markets, downloaded to your machine |
| `strategies` | breakout, pullback, mean reversion, liquidity sweep, long term |
| `simulator` | 10,000 outcomes a trade |
| `approvals` | nothing runs without you |

## The agents

Every market has its own team of five. With the 15 markets in `data/markets.json` that is 75
agents, and they all report to one head trader, the only one you talk to. A market's team starts
when that market has a setup, so quiet days cost very little. Add a market to the file and it gets a team too.

## The strategies

| | Buys when | Idea |
|---|---|---|
| `breakout` | price closes above its 20 day high on strong volume | classic trend following |
| `pullback` | an uptrend dips to its 20 day average and turns | classic trend following |
| `mean_reversion` | an uptrend drops unusually far below its average | snap back to normal |
| `liquidity_sweep` | price dips under an old low, snaps back and leaves a gap | the kind of setup TJR teaches |
| `long_term` | a market well off its high recovers, held up to a year | patience, in the spirit of Warren Buffett |

The last two are our own rules based on public ideas. Neither person made, reviewed or endorsed them.

To try a new one, text the head trader: *"add a strategy that buys after three red days in an uptrend."*
It writes the file, tests it on every market and shows you the bad results along with the good.

## Your approval

A trade reaches you with its size, stop, target, backtest and simulation. You approve it by typing
its symbol. The exact order is then sealed: change one number afterwards and it will not run.

The approval script needs a person at a keyboard, and `.claude/settings.json` blocks Claude Code from
running it. That guards against an agent getting ahead of itself. It is not protection against someone
with access to your computer.

Your limits are in `agents/limits.json`. The defaults are a 10,000 account, 1% risk a trade and 5 trades at once.

## Good to know

- **Paper only.** No broker is connected, and no real money moves.
- **Daily bars.** Orders are planned after the close and are good for the next day. It is not a day trading bot.
- **Buying only.** It does not short.
- **Prices** come from Yahoo Finance's public feed, for personal use, adjusted for splits but not dividends. Ethereum starts in November 2017.
- **Backtests flatter.** These markets are well known today because they did well. Past results do not tell you what happens next.
- Check that everything works with `python3 agents/check.py`.

This is software for learning and research, not financial advice.
