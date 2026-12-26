import random
import unittest

from ._common import ROOT  # noqa: F401
from lib_r10 import power as P
from lib_r10.gates import BestRunSelection, GateSet, KofN


class TestPower(unittest.TestCase):
    def test_curve(self):
        # base: 200 fair coin flips; plant: raise P(heads) by e; detect: heads share > 0.6
        def plant(base, e, seed):
            r = random.Random(seed)
            return [r.random() < 0.5 + 0.4 * e for _ in range(200)]

        def detect(data, seed):
            s = sum(data) / len(data)
            return {"detected": s > 0.6, "stat": s}

        c = P.power_curve(plant, detect, None, effects=(0.1, 0.5, 1.0), n_seeds=30,
                          negatives={"flat": [True, False] * 100})
        self.assertEqual([r["effect"] for r in c["curve"]], [0.1, 0.5, 1.0])
        self.assertEqual(c["false_positive"]["effect"], 0.0)
        self.assertLessEqual(c["false_positive"]["rate"], 0.1)
        self.assertEqual(c["curve"][-1]["rate"], 1.0)
        self.assertEqual(c["min_detectable_effect"], 0.5)
        self.assertEqual(len(c["curve"][0]["planted_stat"]), 30)
        self.assertFalse(c["below_rule10"])

    def test_sample_size(self):
        r = P.n_for_power_from_pilot(z_pilot=1.959964 + 1.281552, n_pilot=100)
        self.assertEqual(r["n"], 100)
        self.assertEqual(P.n_for_power_from_pilot(z_pilot=(1.959964 + 1.281552) / 2, n_pilot=100)["n"], 400)
        self.assertEqual(P.n_for_power_mean(0.5, 1.0)["n"], 43)
        self.assertTrue(500 <= P.n_for_power_proportions(0.5, 0.6)["n"] <= 525)
        self.assertEqual(P.n_for_power_from_curve({50: 0.5, 100: 0.92, 200: 0.99}), 100)
        lo, hi = P.wilson(27, 30)
        self.assertTrue(lo < 0.9 < hi)


class TestGates(unittest.TestCase):
    def test_every_gate_on_its_own(self):
        G = GateSet("t").expect("NC bede", "NC timm", "PC 25%")
        G.record("NC bede", True, 1.2, "|z|<4", run="zl")
        G.record("NC timm", True, 0.3, "|z|<4", run="zl")
        v = G.verdict()
        self.assertFalse(v["all_passed"])                       # PC never run
        self.assertEqual(v["gates"]["PC 25%"]["status"], "not run")
        G.record("PC 25%", True, 0.95, ">=0.9", run="30 seeds")
        self.assertTrue(G.verdict()["all_passed"])
        G.record("NC bede", False, 4.4, "|z|<4", run="rf")      # a second run fails: the gate fails
        v = G.verdict()
        self.assertFalse(v["all_passed"])
        self.assertEqual(v["gates"]["NC bede"]["failed_runs"], ["rf"])
        self.assertEqual(len(v["runs"]), 4)

    def test_refusals(self):
        with self.assertRaises(KofN):
            GateSet(k=2)
        with self.assertRaises(KofN):
            GateSet(min_pass=3)
        G = GateSet()
        for f in (G.best_run, G.select_best, G.pick):
            with self.assertRaises(BestRunSelection):
                f()
        with self.assertRaises(KofN):
            G.any_of("a", "b")


if __name__ == "__main__":
    unittest.main()
