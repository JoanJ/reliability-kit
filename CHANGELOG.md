# Changelog

## Unreleased

- Refactored layout: code in `reliability_kit/` package; numbered content folders renamed to `program/`, `slos/`, `alerting/`, `incidents/`, `fireline/`, `agents/`, `metrics/`.
- Commands use `python -m reliability_kit.<module>`.

## [0.1.0] - 2026-11-29

- Fixed `reliability_kit/report.py`: `team_size` from config/`--team-size`; invalid `due_date` guarded.
- Added shared `common.py` helpers (`config/cfg`, `read_csv`, `write_csv`).
- Added basic unit tests and CI coverage for scripts.
- README/CI docs updated to reflect current behavior.
