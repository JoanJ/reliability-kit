# Reliability Kit

**Your SRE program in a weekend: SLOs, on-call, incidents and AI triage, all from one YAML file.**

[![PyPI](https://img.shields.io/pypi/v/reliability-kit)](https://pypi.org/project/reliability-kit/)
[![CI](https://github.com/JoanJ/reliability-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/JoanJ/reliability-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/JoanJ/reliability-kit/blob/main/LICENSE)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)

Templates, SLOs, alerting, incident process, plus AI agents that do the boring parts.
MIT licensed. No signup, no SaaS, no dependencies.

![rk init, rk generate and rk incident in a terminal](https://raw.githubusercontent.com/JoanJ/reliability-kit/main/docs/demo.gif)

Declare an incident in one command — postmortem file, Slack channel and banner, bridge link:

```console
$ rk incident --severity sev-2 --service checkout --summary "5xx spike after deploy" --ic Ana

channel : #inc-20261207-2111-checkout
bridge  : https://meet.google.com/xxx-yyyy-zzz
postmortem: incidents/INC-20261207-2111-checkout/postmortem.md

:rotating_light: *INCIDENT DECLARED — SEV-2*
*What:* 5xx spike after deploy
*Service:* checkout
*Declared:* 21:11 (Europe/Madrid) by sre@acme.example
*Channel:* `inc-20261207-2111-checkout`
*Bridge:* https://meet.google.com/xxx-yyyy-zzz
*Postmortem:* `incidents/INC-20261207-2111-checkout/postmortem.md`
_Severity per severity-matrix.md · IC: Ana · Comms every 30 min for sev-1/2_
```

With `SLACK_BOT_TOKEN` set, it creates the channel and posts the banner for you.

## Why this exists

Most teams don't have a reliability problem, they have a *definition* problem:
everything becomes an alert, every incident is ad-hoc, and nobody can prove
whether things are getting better. This kit is the 90-day program that fixes
all three at once.

## Quickstart

```bash
pipx install reliability-kit   # or: pip install reliability-kit
rk init my-kit && cd my-kit    # kit.yaml + every template, yours to edit
$EDITOR kit.yaml               # 15 questions about your team
rk generate --check
ls output/                     # every template, filled with YOUR values
rk export                       # alert decisions → PrometheusRule / Datadog / Kibana manifests
```

Requires Python 3.9+. Commit `my-kit/` to your own repo: it holds your
`kit.yaml`, filled-in CSVs and declared incidents.

## What you get

A rendered example for a 40-engineer company (`Acme Corp`) — this is what
`rk generate` writes for you:

| File | What it is |
| --- | --- |
| [90-day plan](https://github.com/JoanJ/reliability-kit/blob/main/examples/example/output/program/90-day-plan.md) | The rollout: phases, owners, metrics to report each month |
| [Severity matrix](https://github.com/JoanJ/reliability-kit/blob/main/examples/example/output/incidents/severity-matrix.md) | Sev-1 to sev-4: impact, response time, who's involved, comms |
| [Postmortem template](https://github.com/JoanJ/reliability-kit/blob/main/examples/example/output/incidents/postmortem-template.md) | Blameless, with timeline and action items |
| [Error-budget policy](https://github.com/JoanJ/reliability-kit/blob/main/examples/example/output/slos/error-budget-policy.md) | What happens when an SLO burns: watch, freeze, sev-2 |
| [On-call policy](https://github.com/JoanJ/reliability-kit/blob/main/examples/example/output/alerting/on-call-policy.md) | Rotation, handover, paging rules |
| [AI guardrails](https://github.com/JoanJ/reliability-kit/blob/main/examples/example/output/agents/guardrails.md) | What agents may and may not do, from your `ai_policy` |

[Browse all rendered files →](https://github.com/JoanJ/reliability-kit/tree/main/examples/example/output)

## Commands — the kit runs, it doesn't just describe

| Command | What it does |
| --- | --- |
| `rk init [dir]` | Create a kit directory: `kit.yaml` + every template (never overwrites) |
| `rk generate --check` | Render every template with your `kit.yaml` into `output/` |
| `rk incident --severity sev-2 --service checkout --summary "5xx spike"` | **Declare an incident**: pre-filled postmortem, Slack channel and banner, bridge link |
| `rk alerts` | Score every alert: keep / downgrade / kill + pages-per-week summary (`--write` saves decisions) |
| `rk export` | Write the decisions in `alert-audit.csv` as PrometheusRule / Datadog monitor / Kibana rule manifests |
| `rk fireline` | This week's Fireline rotation → `#fireline` banner + Monday agenda |
| `rk slo --slo 99.9 --total 1000000 --failed 42` | SLI, budget used/remaining, burn rate, and the policy verdict |
| `rk report` | Monthly reliability report from the kit's CSVs, with overdue actions |

`rk export` turns those decisions into manifests your system ingests —
PrometheusRule, Datadog monitors and Kibana rules ship in the kit. Fork one
by copying it into `exports/<format>/` in your kit, or drop in your own
`<format>/` directory with any YAML/JSON shape: the kit never needs to know
your stack. Commit `output/exports/` and let ArgoCD sync it.

`rk fireline` rotates the incident front door through the teams in `kit.yaml`.
The first run creates `fireline/roster.csv` — one name per team, and the
banner pages exactly those people:

```csv
team,person
SRE,Maria
QA,Yuki
Platform,Diego
Data,Aisha
```

Fill it in before the first Monday — with an empty roster the banner just
says so instead of naming anyone.

Every command works on the current directory (or `$RK_KIT_DIR`). Edit any
template in your kit and it overrides the packaged one.

## Agent skills

`skills/` ships the kit's on-demand commands as
[Agent Skills](https://agentskills.io) — plain `SKILL.md` files in the open
format that Claude Code, Cursor, Gemini CLI, Codex and OpenCode load. Copy
or symlink `skills/<name>/` into your agent's skills directory (for example
`.claude/skills/`, `.cursor/skills/`, `.gemini/skills/`,
`~/.config/opencode/skills/`):

| Skill | What it does |
| --- | --- |
| `rk-incident` | Declare an incident: gathers severity, service and IC from a human first, then runs `rk incident` |
| `rk-report` | Monthly reliability report, overdue actions first |
| `rk doctor`   | Validate kit setup: check example data, roster names, row markers |
| `rk-fireline` | This week's Fireline banner + Monday agenda |

`rk incident` stays on-demand — nobody declares a sev-1 on a timer. The
periodic commands belong on a schedule: copy
[`examples/scheduled-reliability.yml`](examples/scheduled-reliability.yml)
into `.github/workflows/` of your kit repo for a monthly report and a
Monday fireline banner — schedules reviewed and versioned like any other
GitOps change.

## How adaptation works

Everything renders from one file, [`kit.yaml`](https://github.com/JoanJ/reliability-kit/blob/main/reliability_kit/templates/kit.yaml):

```yaml
company: Acme Corp
team_size: 40
on_call: follow-the-sun
stack: { metrics: Grafana, paging: PagerDuty, incidents: Linear }
ai_policy: human-approval-required
services: [checkout, login, search]
```

A startup with 5 engineers and a 500-person platform org both get a program
that fits them, with zero manual editing.

## The AI layer

Agents that help with triage, postmortems, runbooks and SLO drafting — built
on four principles:

1. **Agents gather, humans decide** — the triage agent has logs, dashboards
   and recent deploys ready before the bridge opens; it never writes to prod
2. **Postmortem drafting, not postmortem writing** — a human owns the final text
3. **Read-only by default** — write access only behind an approval gate with
   a blast-radius limit, everything logged
4. **Evaluated like code** — evals measure acceptance rate, time saved and
   false correlations, so you can prove the agent earns its keep

Your `ai_policy` setting renders into the guardrails and agent definitions,
so the policy follows your company's risk tolerance.

## Principles

- Templates you can read in one sitting, not a framework
- Stdlib only — a new user runs it in 30 seconds or they won't
- Works with your stack, not instead of it
- Every file is a starting point: fork it, break it, send it back

## Contributing

PRs that add a real-world example, fix a wrong assumption, or cover a new
stack are the most welcome. See [CONTRIBUTING.md](https://github.com/JoanJ/reliability-kit/blob/main/CONTRIBUTING.md)
for development setup, tests and releases.

## License

[MIT](https://github.com/JoanJ/reliability-kit/blob/main/LICENSE) — use it commercially, no attribution required (a star is nicer).
