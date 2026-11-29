#!/usr/bin/env python3
"""Monthly reliability report from the kit's CSVs."""
import argparse
import datetime
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import ROOT, cfg, read_csv  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--month", default=None, help="YYYY-MM (default: current)")
    ap.add_argument("--team-size", type=int, default=None)
    args = ap.parse_args()
    today = datetime.date.today()
    month = args.month or today.strftime("%Y-%m")
    size = args.team_size if args.team_size and args.team_size > 0 else int(cfg("team_size", 10) or 10)
    if size <= 0:
        size = 10

    actions = read_csv(ROOT / "30-incidents/action-tracker.csv")
    alerts = read_csv(ROOT / "20-alerting/alert-audit.csv")
    closed = [a for a in actions if (a.get("status") or "").lower() in ("done", "closed", "verified")]
    overdue = []
    for a in actions:
        if a in closed:
            continue
        raw = (a.get("due_date") or "").strip()
        if not raw:
            continue
        try:
            due = datetime.date.fromisoformat(raw)
        except ValueError:
            print(f"warning: invalid due_date {raw!r}", file=sys.stderr)
            continue
        if due < today:
            overdue.append(a)

    closure = f"{100 * len(closed) / len(actions):.0f}%" if actions else "n/a (0 actions)"
    if alerts:
        pages = sum(float(a.get("pages_per_week") or 0) for a in alerts)
        actionable = sum(float(a.get("actionable_pct") or 0) for a in alerts) / len(alerts)
        runbooks = 100 * sum(1 for a in alerts if (a.get("has_runbook") or "").lower() == "yes") / len(alerts)
        alert_line = f"{pages:.1f} total ({pages / size:.1f}/person/week at {size} people)   actionable {actionable:.0f}%   with runbook {runbooks:.0f}%   alerts {len(alerts)}"
    else:
        actionable = None
        alert_line = "NEEDS SOURCE — no rows in alert-audit.csv"

    print(f"""RELIABILITY REPORT — {month}
Pages/SRE/week:      {alert_line}
Alerts actionable:   {f'{actionable:.0f}%' if alerts else 'NEEDS SOURCE'}  (target 100%)
SLO coverage:        NEEDS SOURCE — from {ROOT.name}/10-slos worksheet
MTTR sev-1/2:        NEEDS SOURCE — from incident timelines
Postmortem actions:  {closure} closed   |   overdue: {len(overdue)}  (target 80% closed ≤30d)
Burn:                NEEDS SOURCE — from the SLO dashboard
Toil:                NEEDS SOURCE — estimate from the alert audit
""")
    if overdue:
        print("OVERDUE ACTIONS")
        for a in overdue:
            print(f"  [{a.get('due_date')}] {a.get('action')} — {a.get('owner') or 'NO OWNER'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
