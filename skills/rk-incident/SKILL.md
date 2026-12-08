---
name: rk-incident
description: Declares a production incident with Reliability Kit — creates the pre-filled postmortem file, Slack channel and banner, and bridge link with one rk incident command. Use when the user asks to declare, open or start an incident, create a sev-1/sev-2/sev-3/sev-4 record, or announce an outage or regression for a service.
---

# Declare an incident (`rk incident`)

Imperative, on-demand action. The kit's guardrail applies: **agents gather,
humans decide.** The command creates a real Slack channel and posts a real
banner — confirm every detail with the human before running it.

## Steps

1. **Find the kit directory**: `$RK_KIT_DIR` if set, otherwise the current
   directory. It must contain `kit.yaml` — if it does not, ask where the kit
   lives (or offer `rk init <dir>`).
2. **Confirm with the human** — never guess:
   - **severity**: sev-1..sev-N per the kit's severity matrix
     (`output/incidents/severity-matrix.md`) — when impact is unclear, ask
   - **service**: one of the kit's services
   - **summary**: one line, what is happening
   - **incident commander**: who runs it
3. **Preview first** when you want to show before creating: add `--no-slack`
   — it writes the postmortem and prints the banner without touching Slack.
4. Declare:

   ```bash
   rk incident --severity sev-2 --service checkout \
     --summary "5xx spike after deploy" --ic "Ana"
   ```

5. **Relay the output** to the human: channel name, bridge URL, postmortem
   path, and the banner. If `SLACK_BOT_TOKEN` / `SLACK_WEBHOOK_URL` is not
   set, nothing was posted — say so and tell them to post the banner
   manually.
6. Offer the next moves: open the postmortem and **draft** the timeline
   (a human owns the final text), pull the runbook, and start the comms
   cadence from the severity matrix (sev-1/2: update every 30 minutes).

## Never

- Run the command without showing the human the exact command first — it
  has real side effects.
- Invent a severity. Read the severity matrix, ask when in doubt.
- Declare twice for the same event: check `incidents/` for an open incident
  on the same service first.
