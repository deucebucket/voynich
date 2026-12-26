import unittest

import numpy as np

from ._common import needs_data10
from lib_r10 import nulls as N, paths
from lib_r10.frame import Frame


def once_pi_tokens(toks):
    import collections
    c = collections.Counter(t["w"] for t in toks)
    pis = [t for t in toks if t["pi"]]
    return sum(c[t["w"]] == 1 for t in pis) / len(pis)


def once_pi_frame(F):
    once = F.counts()[F.wid] == 1
    return float(once[F.pi].mean())


class TestPure(unittest.TestCase):
    def test_empirical_p(self):
        v = list(range(99))
        self.assertAlmostEqual(N.empirical_p(1000, v), 1 / 100)
        self.assertAlmostEqual(N.empirical_p(-1, v), 1.0)
        self.assertAlmostEqual(N.empirical_p(-1, v, "less"), 1 / 100)
        self.assertAlmostEqual(N.empirical_p(49, v, "two-sided"), 1.0)

    def test_holm(self):
        self.assertEqual(N.holm([0.01, 0.04, 0.03, None]), [0.03, 0.06, 0.06, None])
        self.assertEqual(N.holm([0.5]), [0.5])

    def test_parametric_p_and_holm_floor(self):
        self.assertAlmostEqual(N.p_from_z(1.959964, "two-sided"), 0.05, places=5)
        self.assertAlmostEqual(N.p_from_z(1.644854), 0.05, places=5)
        self.assertGreater(N.p_from_z(30.0), 0.0)          # erfc keeps the tail (1 - cdf would be 0)
        self.assertEqual(N.draws_for_holm(792), 15840)
        from lib_r10 import strata as S
        cells = [dict(N.summarize(5.0, [0.0, 1.0] * 10), stratum="all") for _ in range(10)]
        info = S.apply_holm(cells)
        self.assertEqual(info["family_size"], 10)
        self.assertEqual(info["draws_needed_for_empirical_holm"], 200)
        self.assertTrue(all(c["holm_floor_blocked"] for c in cells))     # 20 draws, 10 tests: floor 0.048 * 10
        self.assertTrue(all(c["p_holm_z"] < 1e-3 for c in cells))

    def test_summarize_fields(self):
        r = N.summarize(3.0, [1.0, 2.0, 1.5] * 10, kind="x", seed0=5, min_draws=200)
        for k in ("observed", "null_mean", "null_sd", "z", "ratio", "p_emp", "n_seeds", "null_values"):
            self.assertIn(k, r)
        self.assertEqual(r["n_seeds"], 30)
        self.assertTrue(r["below_rule10"])
        self.assertEqual(N.summarize(1.0, [1.0] * 20)["saturated"], True)

    def test_permutation_test(self):
        rng = np.random.default_rng(0)
        x = np.concatenate([rng.normal(1, 1, 200), rng.normal(0, 1, 200)])
        lab = np.array([1] * 200 + [0] * 200)
        stat = lambda d, l: float(d[l == 1].mean() - d[l == 0].mean())  # noqa: E731
        r = N.permutation_test(stat, x, lab, n_perm=300, min_draws=300)
        self.assertLess(r["p_emp"], 0.01)
        self.assertEqual(len(r["null_values"]), 300)
        blocks = np.repeat(np.arange(4), 100)
        p = N.permute_labels(lab, 3, blocks)
        for b in range(4):
            self.assertEqual(sorted(p[blocks == b]), sorted(lab[blocks == b]))


@needs_data10
class TestCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.L = paths.ensure_lib10()
        cls.toks = cls.L.load_corpus("voynich_running", version="10b")

    def test_token_path_equals_lib10_null_dist(self):
        a = N.run_null(once_pi_tokens, self.toks, "within_page", n_seeds=6, seed0=1000, min_draws=6)
        b = self.L.null_dist(once_pi_tokens, self.toks, "within_page", n_seeds=6, seed0=1000, keep_values=True)
        self.assertEqual(a["null_values"], b["null_values"])
        self.assertAlmostEqual(a["observed"], b["real"])
        self.assertAlmostEqual(a["z"], b["z"])

    def test_frame_matches_tokens(self):
        F = Frame.from_tokens(self.toks)
        self.assertAlmostEqual(once_pi_frame(F), once_pi_tokens(self.toks))
        a = N.run_null(once_pi_frame, F, "within_page", n_seeds=60, min_draws=60)
        b = N.run_null(once_pi_tokens, self.toks, "within_page", n_seeds=12, min_draws=12)
        # different draws, same null: means agree within a few sd of the mean
        self.assertLess(abs(a["null_mean"] - b["null_mean"]), 4 * a["null_sd"])
        # a within-page permutation keeps every page's word bag
        P = F.permuted("within_page", 7)
        for pg in (0, 5, 100):
            self.assertEqual(sorted(F.wid[F.pg == pg]), sorted(P.wid[P.pg == pg]))
        self.assertEqual(N.run_null(once_pi_frame, F, n_seeds=5, min_draws=5)["null_values"],
                         N.run_null(once_pi_frame, F, n_seeds=5, min_draws=5)["null_values"])

    def test_subset(self):
        F = Frame.from_tokens(self.toks)
        G = F.subset(F.meta["cu"] == "A")
        self.assertEqual(G.n, sum(t["cu"] == "A" for t in self.toks))
        self.assertEqual(int(G.pg.max()) + 1, len({t["pg"] for t in self.toks if t["cu"] == "A"}))


if __name__ == "__main__":
    unittest.main()
