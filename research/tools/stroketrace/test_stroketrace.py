"""python3 -m unittest tools.stroketrace.test_stroketrace"""
import unittest

import numpy as np
import cv2

from . import lines as LN, metrics as M, skeleton as S, trace as T, extra


class Skeleton(unittest.TestCase):
    def test_thin_line_is_one_pixel(self):
        m = np.zeros((40, 80), bool)
        m[18:24, 10:70] = True
        sk = S.thin(m)
        self.assertTrue(sk.any())
        self.assertLessEqual(sk[:, 30].sum(), 1)

    def test_cross_has_one_junction(self):
        m = np.zeros((80, 80), np.uint8)
        cv2.line(m, (10, 40), (70, 40), 1, 5)
        cv2.line(m, (40, 10), (40, 70), 1, 5)
        sk = S.thin(m.astype(bool))
        nodes, edges = S.graph(sk)
        edges = S.prune(nodes, edges, np.full(m.shape, 5.0))
        j = S.junction_points(nodes, edges)
        self.assertEqual(len(j), 1)
        self.assertLess(abs(j[0][0] - 40) + abs(j[0][1] - 40), 6)
        chains, _ = S.strokes(nodes, edges)
        self.assertEqual(len(chains), 2)            # two straight strokes through the crossing

    def test_ring_is_closed_loop(self):
        m = np.zeros((80, 80), np.uint8)
        cv2.circle(m, (40, 40), 20, 1, 5)
        nodes, edges = S.graph(S.thin(m.astype(bool)))
        self.assertEqual(len(edges), 1)
        self.assertEqual(edges[0]["a"], edges[0]["b"])


class Trace(unittest.TestCase):
    def test_synthetic_line_traced(self):
        p = np.zeros((60, 120), np.float32)
        cv2.line(p, (10, 30), (110, 30), 1.0, 5)
        r = T.trace_image(np.zeros((60, 120, 3), np.uint8), prob=p)
        self.assertEqual(len(r["strokes"]), 1)
        s = r["strokes"][0]
        self.assertGreater(s["length"], 90)
        self.assertLess(np.abs(s["dense"][:, 1] - 30).max(), 1.5)

    def test_bezier_path(self):
        d = T.catmull_bezier(np.array([[0, 0], [10, 0], [20, 5]], float))
        self.assertTrue(d.startswith("M0.0 0.0C"))


class Metrics(unittest.TestCase):
    def test_identity_scores_one(self):
        gt = [np.array([[10, 10], [50, 40]], float)]
        r = M.evaluate(gt, gt, (60, 60), [(20, 20)], [(21, 20)])
        self.assertAlmostEqual(r["cl_f"], 1.0)
        self.assertEqual(r["junction_recall"], 1.0)

    def test_offset_beyond_tolerance(self):
        gt = [np.array([[10, 10], [50, 10]], float)]
        pr = [np.array([[10, 20], [50, 20]], float)]
        self.assertEqual(M.evaluate(gt, pr, (40, 60))["cl_f"], 0.0)


class Lines(unittest.TestCase):
    def test_tail_from_upper_line(self):
        lines = [dict(id="1", cy=50.0, pitch=60.0, x0=0, x1=300), dict(id="2", cy=110.0, pitch=60.0, x0=0, x1=300)]
        body = np.stack([np.linspace(100, 160, 61), np.full(61, 50.0)], 1)            # in line 1's core
        tail = np.stack([np.linspace(160, 170, 61), np.linspace(50, 112, 61)], 1)    # down into line 2
        dense = np.vstack([body, tail[1:]])
        w = np.concatenate([np.full(80, 5.0), np.linspace(5, 2, len(dense) - 80)])
        st = dict(dense=dense, dense_w=w, free_ends=[True, True], comp=1, length=len(dense))
        LN.assign([st], lines)
        self.assertTrue(st["cross"])
        self.assertEqual(st["origin"], "1")


class Extra(unittest.TestCase):
    def test_folio_normalization(self):
        self.assertEqual(extra.norm_folio("f008r"), "f8r")
        self.assertEqual(extra.norm_folio("f070v1"), "f70v1")
        self.assertEqual(extra.page_from_image("/x/0017-f8r.jpg"), "f8r")


if __name__ == "__main__":
    unittest.main()


def _synthetic_page(seed=3):
    """A vellum page on a white photo background: one dark written line and one faint 'erased' stroke."""
    rng = np.random.default_rng(seed)
    img = np.full((700, 600, 3), 250, np.uint8)                              # photo background
    page = np.clip(rng.normal(196, 6, (640, 540)), 0, 255)                   # vellum with grain
    page = cv2.GaussianBlur(page, (0, 0), 1.0)
    img[30:670, 30:570] = np.stack([page + 8, page, page - 25], -1).clip(0, 255).astype(np.uint8)
    cv2.line(img, (120, 200), (480, 200), (60, 50, 40), 5)                   # plain ink
    cv2.line(img, (150, 450), (420, 450), (170, 160, 135), 3)                # faint residue, ~25 levels darker
    return img


class ErasureFinder(unittest.TestCase):
    def test_faint_stroke_bright_plain_ink_dim_background_black(self):
        from .erasure import erasure, page_mask
        img = _synthetic_page()
        e = erasure(img)
        faint = e[448:453, 170:400].mean()
        vellum = e[380:420, 170:400].mean()
        self.assertGreater(faint, vellum + 60)                               # the faint stroke stands out
        self.assertEqual(int(np.median(e[198:203, 150:450])), 70)            # plain ink drawn dim
        self.assertEqual(int(e[5:20, 5:20].max()), 0)                        # outside the page: black
        pm = page_mask(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32))
        self.assertGreater(pm[40:660, 40:560].mean(), 0.97)
        self.assertFalse(pm[:20].any())


class FilterRender(unittest.TestCase):
    def test_only_renders_the_named_layers_and_preset_names_known_layers(self):
        import json
        import tempfile
        from pathlib import Path
        from PIL import Image
        from . import filters
        known = {l[0] for l in filters.LAYERS}
        self.assertTrue(set(filters.PRESET) <= known)
        self.assertEqual(filters.PRESET[:4], ["redfree", "inverted", "gamma4", "erasure"])   # filters-v4 put redfree first
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "page.jpg"
            Image.fromarray(_synthetic_page()).save(src, quality=95)
            doc = filters.render(src, Path(d) / "out", only={"inverted", "gamma4", "gamma6", "erasure"})
            self.assertEqual([l["id"] for l in doc["layers"]], ["inverted", "gamma4", "gamma6", "erasure"])
            self.assertEqual(doc["version"], filters.VERSION)
            on_disk = json.loads((Path(d) / "out" / "layers.json").read_text())
            self.assertEqual(on_disk, doc)
            self.assertEqual(sorted(p.name for p in (Path(d) / "out").iterdir()),
                             ["erasure.jpg", "gamma4.jpg", "gamma6.jpg", "inverted.jpg", "layers.json"])
            # round 113's ink-only page is picked up when present, at the page's size
            io = Path(d) / "inkonly"; io.mkdir()
            Image.fromarray(np.zeros((700, 600), np.uint8)).save(io / "page.png")
            doc = filters.render(src, Path(d) / "out2", only={"inverted", "inkonly"}, ink_only_dir=io)
            self.assertEqual([l["id"] for l in doc["layers"]], ["inverted", "inkonly"])


class ErasureCandidates(unittest.TestCase):
    def test_faint_marks_outside_the_writing_are_found_written_lines_are_not(self):
        from .erasure import erasure
        from . import erasure_candidates as ec
        rng = np.random.default_rng(5)
        img = np.full((900, 800, 3), 250, np.uint8)                          # a 60 px photo border, like real scans
        page = cv2.GaussianBlur(np.clip(rng.normal(196, 5, (780, 680)), 0, 255), (0, 0), 1.0)
        img[60:840, 60:740] = np.stack([page + 8, page, page - 25], -1).clip(0, 255).astype(np.uint8)
        for y in (200, 260, 320):                                            # three written lines
            for x in range(150, 560, 40):
                cv2.line(img, (x, y - 12), (x + 18, y + 12), (60, 50, 40), 4)
        for y in range(200, 420, 45):                                        # a faint column in the right margin
            cv2.line(img, (640, y), (650, y + 30), (172, 162, 138), 3)
            cv2.line(img, (650, y + 30), (662, y), (172, 162, 138), 3)
        e = erasure(img)
        ink = np.abs(e.astype(np.int16) - ec.INK_LEVEL) <= 6
        lines = [dict(x=140 / 800, y=(y - 20) / 900, w=440 / 800, h=40 / 900) for y in (200, 260, 320)]
        pd = dict(boxes=lines, strokes=[])
        zone = ec.writing_zone(e.shape, pd, ink)
        from .erasure import page_mask
        pm = page_mask(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32))
        got = ec.candidates(e, ink, zone, block=ec.writing_block(e.shape, pd), pm=pm)
        self.assertTrue(got)
        top = got[0]
        self.assertEqual(top["where"], "margin")
        self.assertTrue(620 <= (top["box"][0] + top["box"][2]) / 2 <= 680, top)
        self.assertFalse([c for c in got if ec.overlap(c["box"], [140, 180, 580, 340]) > 0.5 * (c["box"][2] - c["box"][0]) * (c["box"][3] - c["box"][1])])


class Assembly25(unittest.TestCase):
    """v2.5 stroke-assembly stages (tools/stroketrace/v2/assembly.py) and the loss accounting."""

    @staticmethod
    def _bar(shape=(60, 120), x0=20, x1=100, y=30, w=7):
        m = np.zeros(shape, np.uint8)
        cv2.line(m, (x0, y), (x1, y), 1, w)
        m = m.astype(bool)
        dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
        return m, np.maximum(2.0 * dt - 1.0, 1.0) * m

    def test_end_extend_reaches_mask_edge_and_stays_inside(self):
        from .v2 import assembly as A
        m, width = self._bar()
        nodes, edges = S.graph(S.thin(m))
        before = max(e["path"][:, 1].max() for e in edges), min(e["path"][:, 1].min() for e in edges)
        out, n = A.extend_ends(nodes, edges, m, width, ext_w=2.0)
        after = max(e["path"][:, 1].max() for e in out), min(e["path"][:, 1].min() for e in out)
        self.assertEqual(n, 2)                                        # both free ends extended
        self.assertGreater(after[0], before[0]); self.assertLess(after[1], before[1])
        self.assertGreaterEqual(after[0], 101); self.assertLessEqual(after[1], 19)
        for e in out:
            self.assertTrue(m[e["path"][:, 0], e["path"][:, 1]].all())   # never leaves the ink

    def test_end_extend_leaves_junction_ends_alone(self):
        from .v2 import assembly as A
        m = np.zeros((80, 80), np.uint8)
        cv2.line(m, (10, 40), (70, 40), 1, 5); cv2.line(m, (40, 10), (40, 70), 1, 5)
        m = m.astype(bool)
        nodes, edges = S.graph(S.thin(m))
        out, n = A.extend_ends(nodes, edges, m, np.full(m.shape, 5.0), ext_w=1.0)
        self.assertEqual(len(out), len(edges))
        for e0, e1 in zip(edges, out):                                # junction ends keep their first/last pixel
            deg = S._degree(nodes, edges)
            if deg[e0["a"]] > 1:
                self.assertTrue(np.array_equal(e0["path"][0], e1["path"][0]))
            if deg[e0["b"]] > 1:
                self.assertTrue(np.array_equal(e0["path"][-1], e1["path"][-1]))

    def test_prune_legs_keeps_a_protruding_leg_drops_a_blob_spur(self):
        from .v2 import assembly as A
        nodes = [dict(y=30, x=30, kind="junction", pix=[(30, 30)]), dict(y=30, x=10, kind="end", pix=[(30, 10)]),
                 dict(y=30, x=50, kind="end", pix=[(30, 50)]), dict(y=37, x=30, kind="end", pix=[(37, 30)]),
                 dict(y=33, x=30, kind="end", pix=[(33, 30)])]
        width = np.full((60, 60), 6.0, np.float32)
        prob = np.ones((60, 60), np.float32)
        line = lambda y0, x0, y1, x1: np.stack([np.linspace(y0, y1, max(abs(y1 - y0), abs(x1 - x0)) + 1).round(),
                                                np.linspace(x0, x1, max(abs(y1 - y0), abs(x1 - x0)) + 1).round()], 1).astype(np.int32)
        main = [dict(a=1, b=0, path=line(30, 10, 30, 30)), dict(a=0, b=2, path=line(30, 30, 30, 50))]
        leg = dict(a=0, b=3, path=line(30, 30, 37, 30))               # 7 px: < 1.6 x 6 (v2 prunes it), > 1 x 6 protrusion
        spur = dict(a=0, b=4, path=line(30, 30, 33, 30))              # 3 px: inside the junction blob
        width[37, 30] = 6.0; width[33, 30] = 6.0
        from .v2 import graph2 as G
        self.assertNotIn(leg["path"].tobytes(), [e["path"].tobytes() for e in G.prune(nodes, main + [leg], width)])
        kept = A.prune_legs(nodes, main + [leg, spur], width, prob, leg_w=1.0, leg_p=0.5)
        paths = [e["path"].tobytes() for e in kept]
        self.assertIn(leg["path"].tobytes(), paths)
        self.assertNotIn(spur["path"].tobytes(), paths)
        faint = A.prune_legs(nodes, main + [leg], width, prob * 0.2, leg_w=1.0, leg_p=0.5)
        self.assertNotIn(leg["path"].tobytes(), [e["path"].tobytes() for e in faint])

    def test_ridge_fill_adds_missed_branch(self):
        from .v2 import assembly as A
        m = np.zeros((80, 120), np.uint8)
        cv2.line(m, (10, 40), (110, 40), 1, 5); cv2.line(m, (60, 40), (60, 75), 1, 5)
        m = m.astype(bool)
        ridge = S.thin(m); ridge[44:, :] = False                     # the centre ridge misses the vertical branch
        dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
        sk = A.ridge_fill(ridge, m, np.maximum(2.0 * dt - 1.0, 1.0) * m)
        self.assertTrue(sk[60:70, 57:64].any())
        self.assertTrue((sk <= m).all())
        self.assertLessEqual(sk[:, 30].sum(), 1)

    def test_trace2_flags_default_off_and_shipped_params_unchanged(self):
        from .v2 import trace2
        self.assertNotIn("end_ext_w", trace2.V2_DEFAULTS)           # cli2 params_hash of the shipped rung is unchanged
        p = trace2.params({"prm": {"centre_t": 0.3}}, {"end_ext_w": 2.0})
        self.assertEqual(p["centre_t"], 0.3); self.assertEqual(p["end_ext_w"], 2.0); self.assertEqual(trace2.V2_DEFAULTS["centre_t"], 0.5)
        pr = np.zeros((60, 120), np.float32)
        cv2.line(pr, (20, 30), (100, 30), 1.0, 7)
        base = trace2.trace_image(None, cfg=dict(prob="v1", graph="v21"), probs={"v1": pr})
        ext = trace2.trace_image(None, cfg=dict(prob="v1", graph="v21", end_extend=True), probs={"v1": pr})
        L0 = max(s["length"] for s in base["strokes"]); L1 = max(s["length"] for s in ext["strokes"])
        self.assertGreater(L1, L0 + 3)

    def test_loss_account_charges_first_stage(self):
        from .v2 import loss
        shape = (40, 80)
        sn = dict(strokes=[dict(id="s", pts=[[10, 20], [70, 20]])], junctions=[])
        full = np.zeros(shape, bool); full[20, 10:71] = True
        half = np.zeros(shape, bool); half[20, 10:41] = True
        r = {k: full for k in loss.STAGES}
        r.update(pruned=half, bridged=half, chains=half, final=half)
        acc, info = loss.account(sn, (0, 0), r, np.ones(shape, np.float32), shape)
        self.assertGreater(acc["n_missed"], 20)
        self.assertEqual(acc["first_loss"]["pruned"], acc["n_missed"])
        self.assertAlmostEqual(acc["cover3"]["skel"], 1.0)
        self.assertLess(acc["cover3"]["final"], 0.6)
