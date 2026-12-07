# Changelog

## [Unreleased]

## [0.3.1] - unreleased

First release on PyPI. 0.3.0 was tagged but never published (its tag predates the Python 3.10 fix).

- Python 3.10+ required: GitHub's Ubuntu 26.04 runners no longer offer 3.9 (end of life since October 2025). CI tests 3.10 and latest.
- CI and release workflows use current action versions (checkout v7, setup-python v7, upload-artifact v7, download-artifact v8).

## [0.3.0] - not published

- Installable from PyPI: `pipx install reliability-kit`.
- New `rk init [dir]` creates a kit directory (kit.yaml + every template); never overwrites.
- Commands work on the kit directory (current directory or `$RK_KIT_DIR`), not the install location.
- Templates moved to `reliability_kit/templates/` and ship in the package; a file you edit in your kit directory overrides the packaged one.
- `rk --version`.
- CI: tests the built wheel end to end, runs on PRs and pushes to main, adds a "Run workflow" button.
- New release workflow publishes to PyPI on `v*` tags (trusted publishing).
- Added `rk` command (`pip install -e .`): `rk generate | incident | alerts | fireline | slo | report`.
- Added `pyproject.toml`.
- Removed root compatibility shims (`common.py`, `generate.py`, `incident.py`); use `python3 -m reliability_kit.<module>` or `rk`.
- Fixed `.gitignore` ignoring the tracked `incidents/` templates; only declared incidents (`incidents/INC-*/`) are ignored now.
- README: real clone URL, badges, sample output.
- Python 3.9+ required (3.8 never worked); CI tests 3.9 and latest.
- `generate --out` refuses to delete a folder holding anything it didn't write.
- `incident`: no overwrite when the same service is declared twice in one minute; banner names the IC from `--ic`.
- `fireline --week N` shows that week's dates; invalid weeks rejected.
- `alert_audit`: clear errors for non-numeric values and `--write` without a `decision` column.
- `slo_calc`: rejects `--failed` > `--total`; burn-rate guide has no 5–6x gap.

## [0.2.0] - 2026-11-29

- Refactored layout: runnable code moved to `reliability_kit/` package.
- Renamed numbered content folders to `program/`, `slos/`, `alerting/`, `incidents/`, `fireline/`, `agents/`, `metrics/`.
- Commands now use `python -m reliability_kit.<module>`; root `generate.py`, `incident.py`, `common.py` kept as compatibility shims.
- Updated README, CI, tests, and regenerated example output.

## [0.1.0] - 2026-11-29

- Fixed `reliability_kit/report.py`: `team_size` from config/`--team-size`; invalid `due_date` guarded.
- Added shared `common.py` helpers (`config/cfg`, `read_csv`, `write_csv`).
- Added basic unit tests and CI coverage for scripts.
- README/CI docs updated to reflect current behavior.
