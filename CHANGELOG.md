# Changelog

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
