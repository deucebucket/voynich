import ast
import re
import unittest

from ._common import ROOT, needs_data10
from lib_r10 import carvings as C, paths


def round8_source():
    """tokenize() and UNITS taken from scripts8/81_segmentation.py itself (without running the round)."""
    tree = ast.parse((ROOT / "scripts8" / "81_segmentation.py").read_text())
    ns = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "tokenize":
            exec(compile(ast.Module([node], []), "81_segmentation.py", "exec"), ns)
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "UNITS" for t in node.targets):
            exec(compile(ast.Module([node], []), "81_segmentation.py", "exec"), ns)
    return ns["tokenize"], ns["UNITS"]


def flat(units):
    return "".join(u + ";" if u.startswith("@") else u for u in units)


@needs_data10
class TestCarvings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        L = paths.ensure_lib10()
        cls.L = L
        cls.words = sorted({t["w"] for t in L.load_corpus("voynich_all", version="10b")})

    def test_round8_copy_matches_source(self):
        tok, units = round8_source()
        for name in ("S1", "S2", "S3"):
            self.assertEqual(C.ROUND8_UNITS[name.lower()], units[name])
        pure = [w for w in self.words if re.fullmatch(r"[a-z]+", w)]
        for w in pure:
            for name in ("S1", "S2", "S3"):
                self.assertEqual(C.carve(w, name.lower()), list(tok(w, units[name])), (w, name))

    def test_glyph_is_corpus_10b(self):
        for t in self.L.load_corpus("voynich_running", version="10b")[:5000]:
            self.assertEqual(C.carve(t["w"], "glyph"), t["u"])

    def test_glyph10_is_round10(self):
        for t in self.L.load_corpus("voynich_running")[:5000]:
            self.assertEqual(C.carve(t["w"], "glyph10"), t["u"])

    def test_every_carving_preserves_the_word(self):
        for w in self.words:
            for c in C.CARVINGS:
                self.assertEqual(flat(C.carve(w, c)), w, (w, c))

    def test_stolfi_matches_round114(self):
        import sys
        sys.path.insert(0, str(ROOT / "scripts114"))
        import lib114
        for w in self.words[:3000]:
            self.assertEqual(C.carve(w, "stolfi"), [u[:-1] if u.startswith("@") else u for u in lib114.stolfi_carve(w)])

    def test_rare_code_is_one_unit(self):
        for c in C.CARVINGS:
            self.assertIn("@132", C.carve("ch@132;dy", c))

    def test_non_eva(self):
        self.assertEqual(C.carve("fa19s", "raw", "v101"), list("fa19s"))
        self.assertEqual(C.carve("a@253;b", "raw", "v101"), ["a", "@253", "b"])
        with self.assertRaises(C.NotApplicable):
            C.carve("fa19s", "glyph", "v101")

    def test_carvings_differ(self):
        w = "qokeedy"
        self.assertNotEqual(C.carve(w, "s3"), C.carve(w, "s1"))
        self.assertEqual(len(C.carve(w, "raw")), len(w))


if __name__ == "__main__":
    unittest.main()
