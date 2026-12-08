#!/usr/bin/env python3
"""Create a kit directory: kit.yaml plus every template, ready to edit.

    rk init                # into the current directory
    rk init my-kit         # into ./my-kit (created if needed)

Existing files are never overwritten. Edit kit.yaml, then run `rk generate`
from that directory. Templates you edit there override the packaged ones.
"""
from __future__ import annotations

import argparse
import pathlib
import shutil
import sys

from reliability_kit.common import TEMPLATES
from reliability_kit.export import export_relpaths
from reliability_kit.generate import template_files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", nargs="?", default=".", help="kit directory (default: .)")
    args = ap.parse_args()

    dest = pathlib.Path(args.dir)
    files = [pathlib.Path("kit.yaml"), *template_files(TEMPLATES), *export_relpaths()]
    created = skipped = 0
    for rel in files:
        target = dest / rel
        if target.exists():
            skipped += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TEMPLATES / rel, target)
        created += 1

    print(f"kit in {dest.resolve()}: {created} files created, {skipped} already there (kept)")
    if created:
        where = "" if dest.resolve() == pathlib.Path.cwd().resolve() else f"cd {args.dir} && "
        print(f"next: {where}$EDITOR kit.yaml && rk generate --check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
