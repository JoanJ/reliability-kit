---
name: rk-report
description: Generates the monthly Reliability Kit report with rk report from the kit's CSVs — overdue postmortem action items, open actions by owner, reliability status. Use when the user asks for the monthly reliability report, which action items are overdue, or the status of reliability follow-ups.
---

# Monthly reliability report (`rk report`)

Read-only: it only reads the kit's CSVs (`incidents/action-tracker.csv`,
postmortems, `alerting/alert-audit.csv`). Best run on a schedule — the 1st
of the month — see `examples/scheduled-reliability.yml` in the kit repo.

## Steps

1. **Find the kit directory**: `$RK_KIT_DIR` if set, otherwise the current
   directory with `kit.yaml`. If there is none, ask where the kit lives.
2. Run:

   ```bash
   rk report              # uses team_size from kit.yaml
   rk report --team-size 40   # override when asked
   ```

3. Present the output **leading with overdue actions** — that is the part
   that needs a decision. Group open actions by owner so the follow-up is
   assignable.
4. Offer the obvious next steps: ping the owners of overdue items, update
   due dates in the CSVs and re-run, or draft the monthly summary for the
   team channel.

## Never

- Edit the CSVs yourself to "fix" overdue items — changing a due date or
  status is the team's call, not the report's.
