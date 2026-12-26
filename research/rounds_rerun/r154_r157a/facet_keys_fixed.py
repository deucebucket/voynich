#!/usr/bin/env python3
"""Issue #684: a deterministic copy of scripts154/1541_m4_lexicalized_barcode.py `_balanced_facet_keys`,
for the R154 / R157a reruns.  scripts154 and scripts157 are NOT edited.

The published function builds its facet parity bits from Python's built-in hash(str) % 2, which is salted
per process (PYTHONHASHSEED), so every run of R154 (M4) and R157/R157a (M5, which imports the same function)
built a different simulator.  This copy is identical except that each parity bit is
lib_r10.fixhash.stable_bit(tag): BLAKE2b-64 of the tag's UTF-8 bytes, mod 2.  The facet strings keep the
published format ("<hum>_<bit>", "<org>_<bit>", "<prep>_<bit>"), so everything downstream is unchanged.

Use in a rerun script (the import of 1541 follows scripts157/1571's own way of importing it):

    import importlib, sys
    sys.path.insert(0, str(REPO / "rounds_rerun" / "r154_r157a"))
    import facet_keys_fixed as FK
    M4 = importlib.import_module("1541_m4_lexicalized_barcode")
    FK.patch(M4)        # M4._balanced_facet_keys is now the deterministic version
    # scripts157/1571 calls M4._balanced_facet_keys through the module attribute, so patching the module
    # object it imported (sys.modules["1541_m4_lexicalized_barcode"]) fixes M5 as well.

Which of the two parities a tag gets is a fixed but arbitrary choice (as it was meant to be); the rerun
must still run several simulator seeds and splits (issue #684), and say that the bit assignment is the
fixhash one.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from lib_r10.fixhash import stable_bit  # noqa: E402


def _balanced_facet_keys(tup) -> tuple[str, str, str]:
    """Map a Culpeper 5-tuple (hum, org, sym, prep, dom) to 3 balanced-cardinality facets.
    Same as scripts154 except stable_bit() replaces hash() % 2 (issue #684)."""
    hum, org, sym, prep, _ = tup
    f1 = f"{hum}_{stable_bit(sym)}"     # Slot 1: humoral x symptom parity
    f2 = f"{org}_{stable_bit(hum)}"     # Slot 2: organ x humoral parity
    f3 = f"{prep}_{stable_bit(org)}"    # Slot 3: prep x organ parity
    return f1, f2, f3


balanced_facet_keys_fixed = _balanced_facet_keys


def patch(module):
    """Replace module._balanced_facet_keys with the deterministic copy; returns the original."""
    orig = getattr(module, "_balanced_facet_keys")
    module._balanced_facet_keys = _balanced_facet_keys
    module._balanced_facet_keys_issue684_original = orig
    return orig


if __name__ == "__main__":
    print(_balanced_facet_keys(("sanguine", "liver", "fever", "decoction", "hot")))
