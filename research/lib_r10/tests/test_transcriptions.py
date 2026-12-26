import collections
import unittest

from ._common import needs_data10, needs_sources
from lib_r10 import carvings as C, transcriptions as T

LIB10_KEYS = ("w", "u", "pg", "ln", "li", "lf", "pi", "brk", "cu", "hd", "se", "sa", "lt", "loc", "par", "ok")


@needs_sources
@needs_data10
class TestTranscriptions(unittest.TestCase):
    def test_zl_reproduces_lib10(self):
        """ZL with illegible='strip' equals lib10 corpus 10b line by line on every field except the
        paragraph id of 14 tokens that lib10 leaves outside any paragraph."""
        a = T.load("zl", "raw", "glyph", illegible="strip")
        b = T.load("lib10", "raw", "glyph")
        self.assertEqual(len(a), len(b))
        al, bl = collections.defaultdict(list), collections.defaultdict(list)
        for t in a:
            al[t["ln"]].append(t)
        for t in b:
            bl[t["ln"]].append(t)
        self.assertEqual(set(al), set(bl))
        diff = collections.Counter()
        for ln in al:
            self.assertEqual(len(al[ln]), len(bl[ln]), ln)
            for x, y in zip(al[ln], bl[ln]):
                for k in LIB10_KEYS:
                    diff[k] += x[k] != y[k]
        self.assertEqual({k: v for k, v in diff.items() if v and k != "par"}, {})
        self.assertLessEqual(diff["par"], 20)
        self.assertEqual(len(T.load("zl", "running", "glyph", illegible="strip")),
                         len(T.load("lib10", "running", "glyph")))

    def test_every_transcription_loads_in_lib10_format(self):
        for tid in T.available():
            carving = "glyph" if T.alphabet_of(tid) == "eva" else "raw"
            toks = T.load(tid, "running", carving)
            self.assertGreater(len(toks), 10000, tid)
            for k in LIB10_KEYS + ("tr",):
                self.assertIn(k, toks[0], (tid, k))
            self.assertTrue(all(t["ok"] and t["lt"] == "paragraph" for t in toks))
            self.assertGreater(sum(t["pi"] for t in toks), 200, tid)
            self.assertTrue(all(t["u"] for t in toks))
            # li/lf are consistent with line ids
            for i in range(1, len(toks)):
                if toks[i]["ln"] != toks[i - 1]["ln"]:
                    self.assertTrue(toks[i]["li"] and toks[i - 1]["lf"])

    def test_coverage_metadata(self):
        rep = T.coverage_report()
        for tid, row in rep["transcriptions"].items():
            self.assertGreaterEqual(row["own_lines_in_ref"], 0.999, tid)
            for k in ("page_currier_agrees", "page_hand_agrees", "page_section_agrees"):
                self.assertEqual(row[k], 1.0, (tid, k))
        self.assertGreater(rep["transcriptions"]["zl"]["shared_words_identical"], 0.99)
        self.assertIn("| zl |", T.coverage_markdown(rep))

    def test_rf_paragraphs_from_zl(self):
        rep = T.coverage_report(["rf"])
        self.assertEqual(rep["transcriptions"]["rf"]["pi_source"], "zl_locus")
        self.assertGreater(rep["transcriptions"]["rf"]["pi_running"], 700)

    def test_merge_spaces(self):
        split = T.load("zl", "running", "glyph")
        merged = T.load("zl", "running", "glyph", spaces="merge")
        self.assertLess(len(merged), len(split))
        js = collections.defaultdict(str)
        jm = collections.defaultdict(str)
        for t in split:
            js[t["ln"]] += t["w"]
        for t in merged:
            jm[t["ln"]] += t["w"]
        self.assertEqual(js, jm)
        # an uncertain space survives only before a dropped record (brk) or at line end
        for a, b in zip(merged, merged[1:]):
            if a["sa"] == "uncertain" and not a["lf"]:
                self.assertTrue(b["brk"])

    def test_not_applicable(self):
        with self.assertRaises(C.NotApplicable):
            T.load("gc", "running", "glyph")
        self.assertTrue(T.load("gc", "running", "raw"))


if __name__ == "__main__":
    unittest.main()
