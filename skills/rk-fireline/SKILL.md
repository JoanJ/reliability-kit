---
name: rk-fireline
description: Prints this week's Fireline rotation — the banner for #fireline and the Monday agenda — with rk fireline. Use when the user asks who is on the incident front door this week, wants the fireline banner, the Monday agenda, or the weekly rotation output.
---

# Fireline rotation (`rk fireline`)

Read-only: prints a banner for `#fireline` and this week's Monday agenda.
Best run on a schedule — Monday mornings — see
`examples/scheduled-reliability.yml` in the kit repo.

## Steps

1. **Find the kit directory**: `$RK_KIT_DIR` if set, otherwise the current
   directory with `kit.yaml`. If there is none, ask where the kit lives.
2. First run in a kit creates the roster:

   ```bash
   rk fireline --init      # creates fireline/roster.csv — fill it in
   ```

   If the roster is empty, say so and ask for the rotation instead of
   inventing names.
3. Run:

   ```bash
   rk fireline             # this week
   rk fireline --week 12   # a specific week of the year
   ```

4. Relay the banner **verbatim** for `#fireline`, then summarize the
   Monday agenda (who holds the front door, handover notes, open incidents).

## Never

- Invent roster names — the banner pages real people into an incident role.
