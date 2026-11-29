#!/usr/bin/env python3
"""Compatibility shim. Prefer: python3 -m reliability_kit.incident"""
from reliability_kit.incident import *  # noqa: F401,F403
from reliability_kit.incident import main

if __name__ == "__main__":
    raise SystemExit(main())
