#!/usr/bin/env python3
"""Write the decisions in alert-audit.csv as manifests for other systems.

    rk export                        # every format found
    rk export --format prometheus    # one format
    rk export --check                # fail if any placeholder is left
    rk export --all                  # also export rows decided 'kill'

Templates: packaged under templates/exports/<format>/; fork one by copying it
into exports/<format>/ in your kit directory, or add your own <format>/
directory with any YAML/JSON shape — the kit never needs to know your stack.
Output: output/exports/<format>/ — commit it and let ArgoCD sync it.

The `query` column must be written in the dialect of the format you export to.
Stdlib only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from reliability_kit.common import TEMPLATES, kit_dir, kit_file, read_csv, require_config
from reliability_kit.generate import render, render_each

EXPORT_SUFFIXES = {".yaml", ".yml", ".json"}
# any {{ left at all: an unresolved key, an unclosed {{#each}} or {{/each}}
LEFTOVER = re.compile(r"\{\{\s*(?:#|/|[\w.]+\s*\}\})")


def export_relpaths() -> list[Path]:
    """Kit-relative paths of every packaged export template."""
    root = TEMPLATES / "exports"
    return [Path("exports") / p.relative_to(root)
            for p in sorted(root.rglob("*"))
            if p.is_file() and p.suffix in EXPORT_SUFFIXES]


def discover() -> dict[str, list[str]]:
    """format -> template file names, from the packaged templates and the kit."""
    found: dict[str, set] = {}
    for base in (TEMPLATES / "exports", kit_dir() / "exports"):
        if base.is_dir():
            for p in base.rglob("*"):
                if p.is_file() and p.suffix in EXPORT_SUFFIXES:
                    found.setdefault(p.relative_to(base).parts[0], set()).add(p.name)
    return {fmt: sorted(names) for fmt, names in sorted(found.items())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--format", default=None, help="one format (default: all found)")
    ap.add_argument("--csv", default=None, help="default: alerting/alert-audit.csv in the kit directory")
    ap.add_argument("--out", default="output/exports", help="default: output/exports in the kit directory")
    ap.add_argument("--all", action="store_true", help="include rows whose decision is 'kill'")
    ap.add_argument("--check", action="store_true", help="fail if any placeholder is left")
    args = ap.parse_args()

    cfg = require_config()
    path = Path(args.csv) if args.csv else kit_dir() / "alerting" / "alert-audit.csv"
    if not path.is_file():
        print(f"not found: {path} — run `rk init` or pass --csv", file=sys.stderr)
        return 2

    rows = read_csv(path)
    killed = sum(1 for r in rows if (r.get("decision") or "").strip().lower() == "kill")
    if not args.all:
        rows = [r for r in rows if (r.get("decision") or "").strip().lower() != "kill"]
    if not rows:
        why = "every alert is decided 'kill'" if killed else "alert-audit.csv is empty"
        print(f"nothing to export — {why} (fill it from a 90-day export of your paging tool)")
        return 0

    formats = discover()
    if args.format:
        if args.format not in formats:
            print(f"unknown format '{args.format}' — available: {', '.join(formats)}",
                  file=sys.stderr)
            return 2
        formats = {args.format: formats[args.format]}

    out_root = Path(args.out)
    if not out_root.is_absolute():
        out_root = kit_dir() / out_root

    datasets = {"alert-audit": rows}
    missing: set = set()
    written = 0
    for fmt, names in formats.items():
        for name in names:
            text = kit_file(f"exports/{fmt}/{name}").read_text(encoding="utf-8")
            text = render_each(text, cfg, datasets, missing)  # row keys first, then kit.yaml
            text = render(text, cfg, missing)
            dst = out_root / fmt / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(text, encoding="utf-8")
            written += 1

    note = f" ({killed} 'kill' rows skipped — `--all` includes them)" if killed and not args.all else ""
    print(f"exported {written} files -> {out_root}/" + note)

    if missing:
        print(f"undefined placeholders: {', '.join(sorted(missing))}", file=sys.stderr)
        return 1

    if args.check:
        leftovers = [
            str(p.relative_to(out_root))
            for p in sorted(out_root.rglob("*"))
            if p.is_file() and LEFTOVER.search(p.read_text(encoding="utf-8", errors="ignore"))
        ]
        if leftovers:
            print("unreplaced placeholders in: " + ", ".join(leftovers), file=sys.stderr)
            return 1
        print("check OK: no unreplaced placeholders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
