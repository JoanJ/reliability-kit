# Contributing

Thanks — PRs are how this kit stays true instead of theoretical.

## Most welcome

- **Real-world examples**: anonymized configs, filled-in worksheets, postmortem
  skeletons from actual incidents (no company data, no customer data)
- **New stack presets**: Datadog, Opsgenie, Sentry, Grafana Cloud — as
  examples, not as dependencies
- **Fixes to wrong assumptions**: if a template doesn't fit your org size or
  culture, say so and propose the variant
- **Prompt and eval improvements** for `agents/` — include a failure case
  if you have one

## Less welcome

- Frameworks, dependencies, build steps — this stays stdlib-only and runs in
  30 seconds
- Vendor-specific sales content
- Anything requiring signup to be useful

## Rules for changes

Templates live in `reliability_kit/templates/` (the starter `kit.yaml` too).
Agent skills live in `skills/` as `SKILL.md` files in the
[Agent Skills](https://agentskills.io) format — not in `templates/`.

1. `python3 -m unittest discover -s tests` must pass
2. Don't invent `{{placeholder-name}}` tokens that aren't in `kit.yaml`
3. Every template must stay readable in one sitting
4. Guardrail references (`reliability_kit/templates/agents/guardrails.md`) must stay correct —
   the AI policy is the product
5. Anonymize ruthlessly: no real company names, incidents, or people
6. Changed a template? Regenerate `examples/example/output` (see README → Development)

## Development

```sh
git clone https://github.com/JoanJ/reliability-kit.git && cd reliability-kit
pip install -e .
python3 -m unittest discover -s tests -v
```

Without installing, `python3 -m reliability_kit.<module>` runs the same
commands as `rk <command>`.

CI (`.github/workflows/ci.yml`) runs the tests on the latest Python, checks
the committed example output, then builds the package and runs `rk init` →
`rk generate` from the installed wheel. Re-run it from the Actions tab
("Run workflow").

If you change templates or the example config, regenerate the example output:

```sh
python3 -m reliability_kit.generate --config examples/example/kit.yaml --out examples/example/output --check
```

### Demo GIF

`docs/demo.tape` records the README demo with [vhs](https://github.com/charmbracelet/vhs):
`brew install vhs && vhs docs/demo.tape` writes `docs/demo.gif`. It installs
`rk` from your checkout into a throwaway venv, so re-record after changing
command output.

## Releasing to PyPI

1. Bump `version` in `pyproject.toml` and add the CHANGELOG entry, through a PR.
2. After merging, tag `main` with that version: `git tag vX.Y.Z && git push origin vX.Y.Z`.
3. `.github/workflows/release.yml` tests, builds, publishes to PyPI with
   trusted publishing (no API token in the repo) and creates the GitHub
   release for the tag. PyPI never accepts the same version twice.

## Pull request template

```markdown
## What changed
## Why
## How I validated it (tests / rk generate --check / used it at my company)
## Anonymization confirmed: [ ]
```

## Conduct

Be kind in reviews. People are documenting their worst days at work when they
contribute incident material.
