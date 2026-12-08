#!/usr/bin/env python3
"""Check a kit's setup: configured, still example data, or empty.

    rk doctor    # exit 0 when every file is filled in, 1 while any TODO remains
"""
from __future__ import annotations

import sys

from reliability_kit.common import TEMPLATES, config, kit_dir, read_csv
from reliability_kit.generate import parse_simple_yaml


def _example_rows(rows: list[dict]) -> int:
    """Rows still carrying the shipped 'example' marker in any field."""
    return sum(1 for r in rows if any("example" in (v or "").lower() for v in r.values()))


def main() -> int:
    root = kit_dir()
    checks: list[tuple[bool, str, str]] = []

    # kit.yaml — example while it still holds the template's identity.
    if not (root / "kit.yaml").is_file():
        checks.append((False, "kit.yaml", "missing — run `rk init` here"))
    else:
        tpl = parse_simple_yaml((TEMPLATES / "kit.yaml").read_text(encoding="utf-8"))
        mine = config()
        if not mine.get("company"):
            checks.append((False, "kit.yaml", "no company set"))
        elif mine.get("company") == tpl.get("company") and mine.get("contact") == tpl.get("contact"):
            checks.append((False, "kit.yaml", f'still example data — set company/contact (now "{mine["company"]}")'))
        else:
            checks.append((True, "kit.yaml", f'company "{mine["company"]}"'))

    # roster — names are the payload; teams alone come from kit.yaml.
    roster = read_csv(root / "fireline/roster.csv")
    if not roster:
        checks.append((False, "fireline/roster.csv", "not created — run `rk fireline --init`"))
    else:
        blank = sum(1 for r in roster if not (r.get("person") or "").strip())
        if blank:
            checks.append((False, "fireline/roster.csv", f"{blank} of {len(roster)} teams without a name"))
        else:
            checks.append((True, "fireline/roster.csv", f"{len(roster)} teams, names filled"))

    # alert-audit — you need your own alerts for scoring and export.
    audit_path = root / "alerting/alert-audit.csv"
    audit = read_csv(audit_path)
    if not audit_path.is_file():
        checks.append((False, "alerting/alert-audit.csv", "missing — run `rk init` here"))
    elif not audit:
        checks.append((False, "alerting/alert-audit.csv", "no alerts — add yours to score and export"))
    else:
        bad = _example_rows(audit)
        if bad:
            checks.append((False, "alerting/alert-audit.csv", f"{bad} of {len(audit)} rows still example — replace them"))
        else:
            checks.append((True, "alerting/alert-audit.csv", f"{len(audit)} alerts"))

    # action-tracker — empty is fine at the start; it grows with incidents.
    tracker = root / "incidents/action-tracker.csv"
    actions = read_csv(tracker)
    if not tracker.is_file():
        checks.append((False, "incidents/action-tracker.csv", "missing — run `rk init` here"))
    elif not actions:
        checks.append((True, "incidents/action-tracker.csv", "no actions yet — grows with incidents"))
    else:
        bad = _example_rows(actions)
        if bad:
            checks.append((False, "incidents/action-tracker.csv", f"{bad} of {len(actions)} rows still example — replace them"))
        else:
            checks.append((True, "incidents/action-tracker.csv", f"{len(actions)} actions"))

    width = max(len(rel) for _, rel, _ in checks)
    print(f"KIT DOCTOR — {root}\n")
    for ok, rel, detail in checks:
        print(f"  {rel:<{width}}  {'ok  ' if ok else 'TODO'}  {detail}")

    ready = sum(1 for ok, _, _ in checks if ok)
    if ready == len(checks):
        print(f"\n{ready} of {len(checks)} ready — this kit is set up.")
        return 0
    print(f"\n{ready} of {len(checks)} ready — fill in the TODO files, then run `rk doctor` again.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
