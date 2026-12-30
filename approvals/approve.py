"""Your desk. Nothing is bought until you say so here.

    python3 approvals/approve.py

It needs a person at a keyboard: it refuses to run inside a script or an agent, and
Claude Code is blocked from calling it by .claude/settings.json.
"""
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agents.risk import LIMITS
from approvals import tickets
from data.bars import load


def main():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit("Approvals need you, in your own terminal: python3 approvals/approve.py")
    waiting = tickets.every("waiting")
    if not waiting:
        print("Nothing is waiting for you.")
    for t in waiting:
        if load(t["symbol"])[-1].date != t["date"]:
            tickets.save({**t, "status": "expired"})
            print(f"{t['symbol']} {t['strategy']} from {t['date']} expired. Prices have moved on.\n")
            continue
        if len(tickets.every(*tickets.ACTIVE)) >= LIMITS["open_trades"]:
            print(f"You already have {LIMITS['open_trades']} trades on, the most limits.json allows.")
            break
        print(tickets.show(t))
        answer = input(f"\nType {t['symbol']} to approve, no to decline, or Enter to leave it waiting: ").strip()
        if answer.upper() == t["symbol"]:
            now = datetime.now().isoformat(timespec="seconds")
            tickets.save({**t, "status": "approved", "approved_at": now, "seal": tickets.seal(t)})
            print("Approved. Send it with: python3 agents/execute.py\n")
        elif answer.lower() in ("no", "n"):
            tickets.save({**t, "status": "declined"})
            print("Declined.\n")
        else:
            print("Still waiting.\n")


if __name__ == "__main__":
    main()
