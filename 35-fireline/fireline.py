#!/usr/bin/env python3
"""Build this week's Fireline: rotation, channel banner and Monday agenda.

    python3 35-fireline/fireline.py                 # this ISO week
    python3 35-fireline/fireline.py --week 47       # a specific week
    python3 35-fireline/fireline.py --init          # create roster.csv from kit.yaml
"""
import argparse
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common import config, read_csv, write_csv  # noqa: E402

ROSTER = pathlib.Path(__file__).with_name("roster.csv")


def init_roster() -> None:
    cfg = config()
    teams = cfg.get("teams") or ["SRE", "QA", "Data"]
    if isinstance(teams, str):
        teams = [teams]
    write_csv(ROSTER, [{"team": t, "person": ""} for t in teams], ["team", "person"])
    print(f"created {ROSTER} — fill in one (or more) names per team")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--week", type=int, default=None, help="ISO week (default: current)")
    ap.add_argument("--init", action="store_true", help="create roster.csv from kit.yaml")
    args = ap.parse_args()
    if args.init or not ROSTER.is_file():
        init_roster()
        return 0

    roster = [r for r in read_csv(ROSTER) if (r.get("person") or "").strip()]
    if not roster:
        print(f"roster empty — edit {ROSTER}", file=sys.stderr)
        return 1

    today = datetime.date.today()
    week = args.week or today.isocalendar().week
    monday = today - datetime.timedelta(days=today.weekday())
    sunday = monday + datetime.timedelta(days=6)
    by_team: dict[str, list[str]] = {}
    for r in roster:
        by_team.setdefault(r["team"], []).append(r["person"].strip())
    picks = {t: names[(week - 1) % len(names)] for t, names in by_team.items()}
    leader = next(iter(picks.values()))

    print(f"FIRELINE — week {week} ({monday} → {sunday})\n" + "=" * 60)
    for team, person in picks.items():
        print(f"  {team:10} → {person}")
    banner = [f":fire: *Fireline week {week}* ({monday} → {sunday})", "*On the front door:*",
              *[f"• {t}: {p}" for t, p in picks.items()], f"*Team leader:* {leader}",
              "_Qualify fast, solve same-day, everything else escapes to the owning team's backlog. Blocker = wakes someone at 3am — think twice._"]
    agenda = (f"MONDAY FIRELINE MEETING — week {week}\n"
              "1. Handover: ongoing tickets from last week (outgoing team)\n"
              f"2. Confirm this week's roster: {', '.join(f'{t}={p}' for t, p in picks.items())}\n"
              "3. Release previous week's tickets in the tracker\n"
              "4. Blockers / repeat offenders → candidates for the alert audit\n"
              f"5. Leader: {leader} — owns qualification quality for the week\n")
    print("\n--- post to #fireline ---\n" + "\n".join(banner))
    print("\n--- agenda ---\n" + agenda)
    return 0


if __name__ == "__main__":
    sys.exit(main())
