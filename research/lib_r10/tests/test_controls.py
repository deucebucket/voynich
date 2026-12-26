import json
import unittest

from ._common import needs_data10, needs_sources
from lib_r10 import controls as K, paths


@needs_data10
class TestControls(unittest.TestCase):
    def test_reproduces_data10(self):
        """Laying the full texts on the round-10 skeleton gives the data10 corpora byte for byte."""
        L = paths.ensure_lib10()
        v10 = L.load_corpus("voynich_running")
        for name in K.LANGUAGE:
            got = [{k: v for k, v in t.items() if not k.startswith("sk_")} for t in K.lay_on_skeleton(name, v10)]
            self.assertEqual(got, L.load_corpus(name), name)

    def test_one_call_all_controls(self):
        sets = K.load_set("lib10", "glyph")
        self.assertEqual(list(sets), list(K.SET_ORDER))
        n = len(sets["voynich"])
        for name, toks in sets.items():
            self.assertEqual(len(toks), n, name)
            self.assertEqual(L_skel(toks), L_skel(sets["voynich"]), name)
            self.assertTrue(all(t["src"] == name for t in toks))
        # encrypted Latin is a bijective relabelling of Bede
        a, b = sets["latin_bede"], sets["latin_encrypted"]
        m = {}
        for x, y in zip(a, b):
            for p, q in zip(x["u"], y["u"]):
                self.assertEqual(m.setdefault(p, q), q)
        self.assertEqual(len(set(m.values())), len(m))
        # shuffled Voynich keeps each page's word bag
        self.assertEqual(sorted(t["w"] for t in sets["voynich"] if t["pg"] == "f1r"),
                         sorted(t["w"] for t in sets["voynich_shuffled"] if t["pg"] == "f1r"))
        # language controls carry the skeleton page's metadata, not their own
        self.assertTrue(all(t["cu"] is None for t in sets["latin_bede"]))
        self.assertTrue({t["sk_cu"] for t in sets["latin_bede"]} >= {"A", "B"})

    def test_deterministic(self):
        a = K.load_set("lib10", "glyph", include=("voynich", "timm_generated", "latin_encrypted"))
        b = K.load_set("lib10", "glyph", include=("voynich", "timm_generated", "latin_encrypted"))
        for n in a:
            self.assertEqual(K.digest(a[n]), K.digest(b[n]))

    def test_carve_controls_and_natural(self):
        s = K.load_set("lib10", "s3", include=("voynich", "latin_bede"), carve_controls=True, seg="natural")
        self.assertTrue(any("qu" != u and len(u) > 1 for t in s["latin_bede"] for u in t["u"]))
        self.assertTrue(s["latin_bede"][0]["pg"].startswith("bede"))

    @unittest.skipUnless(paths.CONTROLS_FILE.exists(), "data_r10/controls_r10.json not built")
    def test_stored_matches_rebuild(self):
        man = json.load(open(paths.MANIFEST_FILE))
        for name in K.DERIVED:
            self.assertEqual(K.digest(K.load_stored(name)), man["stored"][name]["sha256"], name)

    @needs_sources
    def test_manifest_matched_sets(self):
        man = json.load(open(paths.MANIFEST_FILE))
        sets = K.load_set("rf", "glyph")
        for n, t in sets.items():
            self.assertEqual(K.digest(t), man["matched_sets"]["rf"]["corpora"][n]["sha256"], n)


def L_skel(toks):
    """Multiset of (words per line) and of (lines per page): equal for every corpus laid on one skeleton."""
    sk = paths.ensure_lib10().skeleton_of(toks)
    return sorted(n for p in sk for n, _ in p["lines"]), sorted(len(p["lines"]) for p in sk)


if __name__ == "__main__":
    unittest.main()
