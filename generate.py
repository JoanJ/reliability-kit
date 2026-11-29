#!/usr/bin/env python3
"""Compatibility shim. Prefer: python3 -m reliability_kit.generate"""
from reliability_kit.generate import *  # noqa: F401,F403
from reliability_kit.generate import main

if __name__ == "__main__":
    raise SystemExit(main())
