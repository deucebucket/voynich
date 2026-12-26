#!/usr/bin/env python3
"""Download every source in world/sources.py into data15/raw/<source>/."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world.fetch import fetch_all  # noqa: E402

if __name__ == "__main__":
    fetch_all(set(sys.argv[1:]) or None)
