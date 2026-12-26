"""lib_r10.leafturn: the fixed R121 detector is invariant to within-page word order and equals the scripts150
function when no page is duplicated.  Synthetic texts only (no Voynich numbers)."""
import random
import unittest

from lib_r10.tests import _common  # noqa: F401  (repo root on sys.path)
from lib_r10 import leafturn as LT

PAGES = [f"f{n}{s}" for n in range(1, 9) for s in "rv"]       # quire A (codicology), 16 pages
ALPHA = list("abcdefgh")


def synth(seed, lead_single=False, couple=0.0):
    rng = random.Random(seed)
    toks = []
    prev = None
    for pg in PAGES:
        words = ["".join(rng.choice(ALPHA) for _ in range(rng.randint(2, 4))) for _ in range(40)]
        if couple and prev and pg.endswith("v"):
            words = [rng.choice(prev) if rng.random() < couple else w for w in words]
        if lead_single:
            words = [rng.choice(ALPHA)] * rng.randint(1, 3) + words
        prev = words
        toks += [{"w": w, "u": list(w), "pg": pg, "hd": "1", "cu": "A"} for w in words]
    return toks


def shuffle_within_page(toks, seed):
    rng = random.Random(seed)
    out, cur = [], []
    for t in toks + [None]:
        if cur and (t is None or t["pg"] != cur[0]["pg"]):
            rng.shuffle(cur)
            out += cur
            cur = []
        if t is not None:
            cur.append(t)
    return out


class TestLeafTurn(unittest.TestCase):
    def test_equals_original_without_duplicates(self):
        toks = synth(1, couple=0.3)
        self.assertEqual(LT.page_list_duplicates(toks), {})
        a = LT.original(toks, n_perm=200, seed=7)
        b = LT.eval_r121_leaf_turn(toks, n_perm=200, seed=7)
        for k in LT.SUMMARY:
            self.assertEqual(a[k], b[k], k)

    def test_invariant_to_within_page_order(self):
        toks = synth(2, lead_single=True, couple=0.3)
        self.assertTrue(LT.page_list_duplicates(toks))
        ref = LT.eval_r121_leaf_turn(toks, n_perm=200, seed=7)
        old_same = 0
        old_ref = LT.original(toks, n_perm=200, seed=7)
        for s in range(5):
            sh = shuffle_within_page(toks, s)
            r = LT.eval_r121_leaf_turn(sh, n_perm=200, seed=7)
            self.assertEqual(r["turn_whole"], ref["turn_whole"])
            self.assertEqual(r["facing_whole"], ref["facing_whole"])
            self.assertEqual(r["_null_turn"], ref["_null_turn"])
            old_same += LT.original(sh, n_perm=200, seed=7)["turn_whole"] == old_ref["turn_whole"]
        self.assertLess(old_same, 5)            # the defect: the old null moves with word order

    def test_detects_planted_coupling(self):
        r = LT.eval_r121_leaf_turn(synth(3, couple=0.5), n_perm=300, seed=1)
        self.assertGreater(r["turn_whole"], 1.05)
        self.assertLess(r["turn_p"], 0.05)


if __name__ == "__main__":
    unittest.main()
