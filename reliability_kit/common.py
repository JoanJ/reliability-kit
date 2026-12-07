"""Shared config and helpers for Reliability Kit scripts. Stdlib only.

The *kit directory* holds your kit.yaml, filled-in CSVs and declared incidents.
It is $RK_KIT_DIR if set, otherwise the current directory (`rk init` creates one).
Templates ship inside the package; a file with the same path in the kit
directory overrides the packaged one.
"""
from __future__ import annotations

import csv
import os
import pathlib
import sys
from functools import lru_cache

from reliability_kit.generate import parse_simple_yaml

TEMPLATES = pathlib.Path(__file__).resolve().parent / "templates"


def kit_dir() -> pathlib.Path:
    return pathlib.Path(os.environ.get("RK_KIT_DIR") or os.getcwd()).resolve()


def kit_file(rel: str) -> pathlib.Path:
    """The kit directory's copy of `rel` if it exists, else the packaged template."""
    own = kit_dir() / rel
    return own if own.exists() else TEMPLATES / rel


@lru_cache(maxsize=None)
def _load(path: pathlib.Path) -> dict:
    return parse_simple_yaml(path.read_text(encoding="utf-8")) if path.is_file() else {}


def config(path: str | pathlib.Path | None = None) -> dict:
    cfg_path = pathlib.Path(path) if path else kit_dir() / "kit.yaml"
    if not cfg_path.is_absolute():
        cfg_path = kit_dir() / cfg_path
    return _load(cfg_path.resolve())


def require_config() -> dict:
    """config(), or exit with a hint when there is no kit.yaml here."""
    if not (kit_dir() / "kit.yaml").is_file():
        print(f"no kit.yaml in {kit_dir()} — run `rk init` here, "
              "or set RK_KIT_DIR to your kit directory", file=sys.stderr)
        raise SystemExit(2)
    return config()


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
    p.parent.mkdir(parents=True, exist_ok=True)
    fields = fieldnames or (list(rows[0].keys()) if rows else [])
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
