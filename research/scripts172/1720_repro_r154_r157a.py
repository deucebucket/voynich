#!/usr/bin/env python3
"""Round 172 reproduction of rounds 154 and 157a with their own scripts, unmodified.

Only the output directory is redirected (results172/repro154, results172/repro157a) so the
published results154/ and results157/ files are not overwritten.  The R154/R157a slot claims
rest on the R144 slot_balance numbers of their simulator arms (M4b, M4c, M5a..M5c); this run
regenerates those numbers.

    python3 scripts172/1720_repro_r154_r157a.py 154
    python3 scripts172/1720_repro_r154_r157a.py 157a
    PYTHONHASHSEED=0 python3 scripts172/1720_repro_r154_r157a.py 154 _h0   # repeat into results172/repro154_h0
"""
import importlib.util
import pathlib
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results172"


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "154":
        sys.path.insert(0, str(BASE / "scripts154"))
        m = load("m154", BASE / "scripts154/1541_m4_lexicalized_barcode.py")
        m.OUT = OUT / ("repro154" + (sys.argv[2] if len(sys.argv) > 2 else ""))
        m.OUT.mkdir(parents=True, exist_ok=True)
        m.main()
    elif which == "157a":
        m = load("m157a", BASE / "scripts157/1572_m5_rerun_157a.py")
        m.m5.OUT = OUT / "repro157a"
        m.m5.OUT.mkdir(parents=True, exist_ok=True)
        m.m5.main()
    else:
        raise SystemExit("usage: 154 | 157a")
