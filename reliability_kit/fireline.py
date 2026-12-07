#!/usr/bin/env python3
"""Build this week's Fireline: rotation, channel banner and Monday agenda.

    rk fireline                 # this ISO week
    rk fireline --week 47       # a specific week
    rk fireline --init          # create fireline/roster.csv from kit.yaml
"""
from __future__ import annotations

import argparse
import datetime
import pathlib
import sys

from reliability_kit.common import config, kit_dir, read_csv, write_csv


def roster_path() -> pathlib.Path:
    return kit_dir() / "fireline" / "roster.csv"


def init_roster() -> None:
    cfg = config()
    teams = cfg.get("teams") or ["SRE", "QA", "Data"]
    if isinstance(teams, str):
        teams = [teams]
    write_csv(roster_path(), [{"team": t, "person": ""} for t in teams], ["team", "person"])
    print(f"created {roster_path()} — fill in one (or more) names per team")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--week", type=int, default=None, help="ISO week (default: current)")
    ap.add_argument("--init", action="store_true", help="create roster.csv from kit.yaml")
    args = ap.parse_args()
    if args.init or not roster_path().is_file():
        init_roster()
        return 0

    roster = [r for r in read_csv(roster_path()) if (r.get("person") or "").strip()]
    if not roster:
        print(f"roster empty — edit {roster_path()}", file=sys.stderr)
        return 1

    today = datetime.date.today()
    year, this_week, _ = today.isocalendar()
    week = args.week or this_week
    try:
        monday = datetime.date.fromisocalendar(year, week, 1)
    except ValueError:
        print(f"invalid ISO week {week} for {year}", file=sys.stderr)
        return 2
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
