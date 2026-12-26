"""Shared test helpers: repo root on sys.path, skip decorators for data that is not in git."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib_r10 import paths  # noqa: E402

HAS_SOURCES = (paths.SOURCES / "ZL3b-n.txt").exists()
HAS_DATA10 = (paths.DATA10 / "corpora10b.json").exists() and (paths.DATA10 / "corpora10.json").exists()

needs_sources = unittest.skipUnless(HAS_SOURCES, "ledger/sources/voynich_nu_transliterations not present")
needs_data10 = unittest.skipUnless(HAS_DATA10, "data10/corpora10*.json not present (gitignored; see AGENTS.md)")
