import subprocess
import sys
import unittest

from ._common import ROOT
from lib_r10 import fixhash as H

PROBE = ("import sys; sys.path.insert(0, %r); from lib_r10 import fixhash as H; "
         "sys.path.insert(0, %r); import facet_keys_fixed as FK; "
         "print(H.stable_hash('sym_dry'), H.stable_seed('r14', 'zl', 3), H.stable_bit('melancholic'), "
         "FK._balanced_facet_keys(('sanguine', 'liver', 'fever', 'decoction', 'hot')), hash('sym_dry'))"
         % (str(ROOT), str(ROOT / "rounds_rerun" / "r154_r157a")))


def run_probe(seed):
    env = {"PYTHONHASHSEED": str(seed), "PATH": "/usr/bin:/bin"}
    out = subprocess.check_output([sys.executable, "-c", PROBE], env=env, cwd="/").decode().strip()
    stable, builtin = out.rsplit(" ", 1)
    return stable, builtin


class TestFixHash(unittest.TestCase):
    def test_reproducible_across_processes(self):
        runs = [run_probe(s) for s in (0, 1, 12345)]
        self.assertEqual(len({r[0] for r in runs}), 1, "stable hashes differ across processes")
        # the built-in hash() is salted: at least two of three processes disagree (the issue #684 bug)
        self.assertGreater(len({r[1] for r in runs}), 1)

    def test_frozen_values(self):
        # Frozen definition: changing these breaks every seed derived from fixhash.
        self.assertEqual(H.stable_hash("abc"), int.from_bytes(__import__("hashlib").blake2b(b"abc", digest_size=8).digest(), "little"))
        self.assertEqual(H.stable_hash("a", "b"), H.stable_hash("a\x1fb"))
        self.assertNotEqual(H.stable_hash(1), H.stable_hash("1x"))
        self.assertLess(H.stable_seed("x"), 2 ** 63)
        self.assertIn(H.stable_bit("x"), (0, 1))
        self.assertEqual(H.stable_rng("s").random(), H.stable_rng("s").random())
        self.assertEqual(H.stable_hash({"b": 1, "a": 2}), H.stable_hash({"a": 2, "b": 1}))

    def test_facet_patch(self):
        sys.path.insert(0, str(ROOT / "rounds_rerun" / "r154_r157a"))
        import types
        import facet_keys_fixed as FK
        mod = types.SimpleNamespace(_balanced_facet_keys=lambda t: ("x", "y", "z"))
        FK.patch(mod)
        f = mod._balanced_facet_keys(("choleric", "heart", "pain", "syrup", "dry"))
        self.assertEqual(len(f), 3)
        self.assertTrue(f[0].startswith("choleric_") and f[1].startswith("heart_") and f[2].startswith("syrup_"))
        self.assertEqual(mod._balanced_facet_keys_issue684_original(None), ("x", "y", "z"))


if __name__ == "__main__":
    unittest.main()
