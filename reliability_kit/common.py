"""Shared config and helpers for Reliability Kit scripts. Stdlib only."""
from __future__ import annotations

import csv
import pathlib
from functools import lru_cache

from reliability_kit.generate import parse_simple_yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def config(path: str | pathlib.Path | None = None) -> dict:
    cfg_path = pathlib.Path(path) if path else ROOT / "kit.yaml"
    if not cfg_path.is_absolute():
        cfg_path = ROOT / cfg_path
    return parse_simple_yaml(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}


def cfg(path: str, default=None):
    cur = config()
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def read_csv(path: str | pathlib.Path) -> list[dict]:
    p = pathlib.Path(path)
    if not p.is_file():
        return []
    with p.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path: str | pathlib.Path, rows: list[dict], fieldnames: list[str] | None = None) -> None:
    p = pathlib.Path(path)
    fields = fieldnames or (list(rows[0].keys()) if rows else [])
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
