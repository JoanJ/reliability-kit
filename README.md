# Reliability Kit

**Your SRE program in a weekend: SLOs, on-call, incidents and AI triage, all from one YAML file.**

[![CI](https://github.com/JoanJ/reliability-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/JoanJ/reliability-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)

Templates, SLOs, alerting, incident process, plus AI agents that do the boring parts.
MIT licensed. No signup, no SaaS, no dependencies.

<!-- TODO: add a demo GIF here (e.g. `vhs` recording of `rk incident` and `rk slo`) -->

```console
$ rk slo --slo 99.9 --total 1000000 --failed 420
measured SLI : 99.9580%   (target 99.9%)
failures     : 420 of 1000000 allowed (1000.0)
budget used  : 42.0%   remaining: 58.0%
verdict      : OK — ship normally
```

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
```

Requires Python 3.10+. No other dependencies.

Your kit directory (the one `rk init` made) holds `kit.yaml`, your filled-in
CSVs and declared incidents. Commit it to your own repo. Every `rk` command
works on the current directory, or on `$RK_KIT_DIR` if set. A template you
edit there overrides the packaged one; templates you leave alone pick up
improvements when you upgrade the package.

## Commands — the kit runs, it doesn't just describe

| Command | What it does |
| --- | --- |
| `rk init [dir]` | Create a kit directory: `kit.yaml` + every template (never overwrites) |
| `rk generate --check` | Render every template with your `kit.yaml` into `output/` |
| `rk incident --severity sev-2 --service checkout --summary "5xx spike"` | **Declare an incident**: creates the pre-filled postmortem (title, date/hour, participants, timeline), the Slack banner and the channel name — posts to Slack automatically if `SLACK_BOT_TOKEN`/`SLACK_WEBHOOK_URL` is set, and adds the bridge from `meeting_room` |
| `rk alerts` | Score every alert: keep / downgrade / kill + pages-per-week summary (`--write` saves decisions) |
| `rk fireline` | This week's Fireline rotation from `roster.csv` → `#fireline` banner + Monday agenda (`--init` to create the roster) |
| `rk slo --slo 99.9 --total 1000000 --failed 42` | SLI, budget used/remaining, burn rate, and the policy verdict (OK / watch / freeze / exhausted) |
| `rk report` | Monthly reliability report computed from the kit's own CSVs, with overdue actions listed |

Without installing, `python3 -m reliability_kit.<module>` runs the same
commands from a clone. All scripts are stdlib-only, fail loudly, and leave a `--selftest` where the
logic is non-trivial (`rk incident ... --selftest`).

## What's inside

`rk init` copies these folders into your kit directory. In this repo they
live in [`reliability_kit/templates/`](https://github.com/JoanJ/reliability-kit/tree/main/reliability_kit/templates).

| Folder | Contents |
| --- | --- |
| `program/` | The 90-day rollout plan — phases, owners, metrics to report |
| `slos/` | SLI/SLO worksheet, error-budget policy, review agenda |
| `alerting/` | Alert audit spreadsheet (with scoring), on-call policy |
| `incidents/` | Severity matrix, blameless postmortem template, action tracker |
| `fireline/` | **Fireline / Intelligent Swarming** — one front door for incident intake |
| `agents/` | **AI layer**: prompts, agent definitions, guardrails, evals |
| `metrics/` | DORA / RED / USE queries and dashboard definitions |

See [`examples/example/`](https://github.com/JoanJ/reliability-kit/tree/main/examples/example) for a filled-in example (`Acme Corp`) and its rendered output.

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

Templates use `{{placeholder-name}}` tokens; `rk generate` substitutes them. A startup
with 5 engineers and a 500-person platform org both get a program that fits
them, with zero manual editing.

## The AI layer (`agents/`)

Agents that help with triage, postmortems, runbooks and SLO drafting — built
on four principles:

1. **Agents gather, humans decide** — the triage agent has logs, dashboards
   and recent deploys ready before the bridge opens; it never writes to prod
2. **Postmortem drafting, not postmortem writing** — a human owns the final text
3. **Read-only by default** — write access only behind an approval gate with
   a blast-radius limit, everything logged
4. **Evaluated like code** — `agents/evals/` measures acceptance rate,
   time saved and false correlations, so you can prove the agent earns its keep

Your `ai_policy` setting renders into the guardrails document and the agent
definitions, so the policy follows your company's risk tolerance.

## Principles

- Templates you can read in one sitting, not a framework
- Stdlib-only generator — a new user runs it in 30 seconds or they won't
- Works with your stack, not instead of it
- Every file is a starting point: fork it, break it, send it back

## Development

```sh
git clone https://github.com/JoanJ/reliability-kit.git && cd reliability-kit
pip install -e .
python3 -m unittest discover -s tests -v
```

CI (`.github/workflows/ci.yml`) runs the tests on Python 3.10 and the latest
Python, checks the committed example output, then builds the package and runs
`rk init` → `rk generate` from the installed wheel. Re-run it any time from
the Actions tab ("Run workflow").

If you change templates or the example config, regenerate the example output:

```sh
python3 -m reliability_kit.generate --config examples/example/kit.yaml --out examples/example/output --check
```

### Releasing to PyPI

1. Bump `version` in `pyproject.toml` and add the CHANGELOG entry, through a PR.
2. After merging, tag `main`: `git tag v0.3.1 && git push origin v0.3.1`.
3. `.github/workflows/release.yml` tests, builds and publishes to PyPI with
   trusted publishing (no API token in the repo).

## Contributing

See [CONTRIBUTING.md](https://github.com/JoanJ/reliability-kit/blob/main/CONTRIBUTING.md). PRs that add a real-world example,
fix a wrong assumption, or cover a new stack are the most welcome.

## License

[MIT](https://github.com/JoanJ/reliability-kit/blob/main/LICENSE) — use it commercially, no attribution required (a star is nicer).
