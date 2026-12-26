import json
import sys
import tempfile
import unittest
import pathlib

from ._common import ROOT, needs_data10, needs_sources
from lib_r10 import nulls as N, results as W, strata as S
from lib_r10.gates import GateSet


def once_pi(F):
    once = F.counts()[F.wid] == 1
    return float(once[F.pi].mean()) if F.pi.any() else float("nan")


def len_pi(F):
    return float(F.nunits[F.pi].mean()) if F.pi.any() else float("nan")


class TestSchema(unittest.TestCase):
    def cell(self, n=200):
        rec = N.summarize(0.5, [0.1 + 0.001 * i for i in range(n)], kind="within_page", seed0=1000)
        c = {"transcription": "zl", "carving": "glyph", "spaces": "split", "view": "running", "stratum": "all",
             "statistic": "once_pi", "n_items": 712, **rec}
        c["controls"] = {"latin_bede": dict(rec, observed=0.12)}
        return c

    def test_validate_and_write(self):
        doc = W.document("demo", "PREREG.md", [self.cell()], config={"x": 1}, gates=GateSet("g").verdict())
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "r.json"
            W.write(p, doc)
            with self.assertRaises(FileExistsError):
                W.write(p, doc)
            back = W.load(p)
            self.assertEqual(back["cells"][0]["n_seeds"], 200)

    def test_rule10_floor(self):
        with self.assertRaises(W.SchemaError):
            W.validate(W._clean(W.document("demo", None, [self.cell(30)])))
        W.validate(W._clean(W.document("demo", None, [self.cell(30)], pilot=True)))
        bad = self.cell()
        bad["null_values"] = bad["null_values"][:-1]
        with self.assertRaises(W.SchemaError):
            W.validate(W._clean(W.document("demo", None, [bad])))

    def test_ledger_reads_it(self):
        """tools/ledger's own readers find a Numbers record and a Null Draws set in every cell and control."""
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from tools.ledger import numbers as LN, results as LR
        doc = W._clean(W.document("demo", None, [self.cell(), self.cell()]))
        recs = LN.records_in(doc, "results14r/x.json")
        paths_ = {r["path"] for r in recs}
        self.assertIn("$.cells[0]", paths_)
        self.assertIn("$.cells[1].controls.latin_bede", paths_)
        r0 = next(r for r in recs if r["path"] == "$.cells[0]")
        self.assertEqual((r0["obs_key"], r0["mean_key"], r0["sd_key"], r0["n"]), ("observed", "null_mean", "null_sd", 200))
        sets = LR.draw_sets(doc, "results14r/x.json")
        self.assertEqual({d["parent"] for d in sets},
                         {"$.cells[0]", "$.cells[1]", "$.cells[0].controls.latin_bede", "$.cells[1].controls.latin_bede"})
        self.assertTrue(all(d["obs_key"] == "observed" and len(d["values"]) == 200 for d in sets))
        self.assertEqual(LR.round_of_results("results14r/eval_14r.json"), "14r")


@needs_sources
@needs_data10
class TestGrid(unittest.TestCase):
    def test_small_grid(self):
        cells = S.run_grid({"once_pi": once_pi, "len_pi": len_pi}, transcriptions=("zl", "gc"),
                           carvings=("glyph", "raw"), axes=("all", "currier"), n_seeds=12, min_tokens=500,
                           controls=("latin_bede", "voynich_shuffled"))
        na = [c for c in cells if c.get("not_applicable")]
        self.assertEqual({(c["transcription"], c["carving"]) for c in na}, {("gc", "glyph")})
        tested = [c for c in cells if c.get("p_emp") is not None]
        self.assertTrue(all(c["holm_family_size"] == len(tested) for c in tested))
        self.assertTrue(all(c["p_holm"] >= c["p_emp"] for c in tested))
        strata = {c["stratum"] for c in tested}
        self.assertEqual(strata, {"all", "currier=A", "currier=B"})
        c = next(c for c in tested if c["transcription"] == "zl" and c["stratum"] == "currier=A"
                 and c["statistic"] == "once_pi")
        self.assertEqual(c["controls"]["latin_bede"]["n_items"], c["n_items"])   # same pages-shape
        self.assertGreater(c["z"], 4)
        # word identity does not depend on the glyph carving: once_pi is identical across carvings
        o = {cc["carving"]: cc["observed"] for cc in tested if cc["transcription"] == "zl"
             and cc["stratum"] == "all" and cc["statistic"] == "once_pi"}
        self.assertAlmostEqual(o["glyph"], o["raw"])
        self.assertIn("| zl | glyph |", S.table(cells))


if __name__ == "__main__":
    unittest.main()
