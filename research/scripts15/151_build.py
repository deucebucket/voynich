#!/usr/bin/env python3
"""Build data15/corpora/*.json and data15/manifest15.json from data15/raw/."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world.build import build_all  # noqa: E402

if __name__ == "__main__":
    build_all()
