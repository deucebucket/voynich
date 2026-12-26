#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 8 (coordinator request, Owner: [project hypothesis, see Research Questions in the ledger]): what are the marks on f1r?

Every non-parchment pixel of the f1r leaf is put in one class:
  own_strong_ink      fine darkness > 2*T_INK (pen strength)
  own_weak_ink        T_INK..2*T_INK and not under a verso mark
  show_through        any other mark lying under the registered mirrored f1v ink or paint
  broad_stain         broad darkness (> 0.04) with no verso mark behind it (leather/handling stain, own paint)
  faint_unexplained   faint fine marks with nothing behind them (specks, creases, faded strokes)
The show-through class is chance-corrected with the verso slid 60-200 px (30 shifts).
Offset: the page that faces f1r today is the inside front cover (image 0002), tested as a mirrored partner
against f1r's decoy null.  Retouching cannot be seen directly; the proxy is how widely the darkness of the
text strokes is spread on f1r compared with every other page (Stolfi: darker ink over fainter strokes).
Outputs results16/f1r_marks.json and results16/examples/f1r_marks.jpg
"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, cv2
from PIL import Image
from ghost16 import config as C, pages, prep, register as R, ghost as G, lines as Ln, pipeline as PL, stats as S


def stroke_darkness(P):
    """Peak fine darkness of each text-like ink component -> (median, IQR/median, share dark, share faint)."""
    t = Ln.textish(P["ink"], P["mask"]).astype(np.uint8)
    n, lab = cv2.connectedComponents(t, connectivity=8)
    if n < 50:
        return None
    pk = np.zeros(n, np.float32)
    np.maximum.at(pk, lab.ravel(), P["d_fine"].ravel())
    pk = pk[1:]
    q1, q2, q3 = np.percentile(pk, [25, 50, 75])
    return {"n_components": int(n - 1), "median_peak": float(q2), "spread_iqr_over_median": float((q3 - q1) / q2),
            "share_dark_gt_0.5": float((pk > 0.5).mean()), "share_faint_lt_0.3": float((pk < 0.3).mean())}


if __name__ == "__main__":
    pairs = json.loads((C.RESULTS / "pairs.json").read_text())
    P, sig = PL.host("f1r")
    st, W = PL.eval_pair(P, sig, "f1v", want_w=True)
    leaf = P["mask"] & W["mask"]
    strong = P["d_fine"] > 2 * C.T_INK
    weak = (P["d_fine"] > C.T_INK) & ~strong
    marked = leaf & ((P["d_fine"] > 0.05) | (P["d_coarse"] > 0.04))
    k = np.ones((7, 7), np.uint8)
    verso = lambda Wx: cv2.dilate(((Wx["s_fine"] > 0.09) | (Wx["s_coarse"] > 0.05)).astype(np.uint8), k).astype(bool)
    vm = verso(W)
    cls = np.zeros(P["mask"].shape, np.uint8)
    cls[marked & strong] = 1
    cls[marked & weak & ~vm & (cls == 0)] = 2
    cls[marked & vm & (cls == 0)] = 3
    cls[marked & (P["d_coarse"] > 0.04) & (cls == 0)] = 4
    cls[marked & (cls == 0)] = 5
    names = {1: "own_strong_ink", 2: "own_weak_ink", 3: "show_through_candidate", 4: "broad_stain_not_from_verso",
             5: "faint_unexplained"}
    nm = int(marked.sum())
    shares = {names[i]: float((cls == i).sum() / nm) for i in names}
    # chance level of the show-through class: verso slid sideways / vertically
    rng = np.random.default_rng(C.SEED)
    null = []
    cand = marked & ~strong
    for _ in range(30):
        dx, dy = (int(rng.integers(60, 200)) * rng.choice([-1, 1]) for _ in range(2))
        v2 = np.roll(np.roll(vm, dx, 1), dy, 0)
        null.append(float((cand & v2 & ~(weak & ~v2)).sum() / nm))
    obs = shares["show_through_candidate"]
    # stain location: share of the stain class within the outer 15% border of the leaf
    ys, xs = np.nonzero(leaf)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    yy, xx = np.mgrid[0:leaf.shape[0], 0:leaf.shape[1]]
    border = leaf & ((yy < y0 + 0.15 * (y1 - y0)) | (yy > y1 - 0.15 * (y1 - y0)) |
                     (xx < x0 + 0.15 * (x1 - x0)) | (xx > x1 - 0.15 * (x1 - x0)))
    stain = cls == 4
    # facing page today: inside front cover
    cover_path = next(p for o, l, p in pages.inventory() if o == 2)
    Pc = R.flip(prep.prep_from_gray(prep.load_gray(cover_path)))
    Mc, info = R.register(P, Pc, sig_a=sig)
    stc = G.pair_stats(P, G.warped_partner(P, Pc, Mc))
    null_p = pairs["f1r"]["null"]
    facing = {"partner": "inside-front-cover", "alpha_fine": stc["alpha_fine"], "alpha_coarse": stc["alpha_coarse"],
              "z_r_fine": PL.z_against(stc["r_fine"], null_p["r_fine"]),
              "z_r_coarse": PL.z_against(stc["r_coarse"], null_p["r_coarse"])}
    # retouching proxy across all pages
    sd = {}
    for l in pages.simple_pages():
        r = stroke_darkness(prep.prep_page(l, PL.page_table()[l]))
        if r:
            sd[l] = r
    labs = list(sd)
    spread = [sd[l]["spread_iqr_over_median"] for l in labs]
    rank = S._rank(spread) / (len(labs) - 1)
    ret = {l: dict(sd[l], spread_percentile=float(rank[labs.index(l)])) for l in C.RETOUCHED if l in sd}
    out = {
        "leaf_pixels": int(leaf.sum()), "marked_pixels": nm, "marked_share_of_leaf": float(nm / leaf.sum()),
        "class_share_of_marked": shares,
        "show_through": {"observed_share": obs, "chance_share_mean": float(np.mean(null)),
                         "chance_share_sd": float(np.std(null)), "z": float((obs - np.mean(null)) / (np.std(null) + 1e-9)),
                         "excess_share": float(obs - np.mean(null)), "n_shifts": 30,
                         "page_alpha_fine": st["alpha_fine"], "page_alpha_coarse": st["alpha_coarse"],
                         "z_r_fine": pairs["f1r"]["partners"]["rv"]["z_r_fine"],
                         "z_r_coarse": pairs["f1r"]["partners"]["rv"]["z_r_coarse"]},
        "offset_from_facing_page": facing,
        "stain": {"share_of_marked": shares["broad_stain_not_from_verso"],
                  "share_of_stain_in_outer_15pct_border": float((stain & border).sum() / max(1, stain.sum())),
                  "border_share_of_leaf": float(border.sum() / leaf.sum())},
        "retouching_proxy": {"f1r_ink_overlap_with_verso": pairs["f1r"]["partners"]["rv"]["ink_overlap"],
                             "retouched_folios": ret, "n_pages_ranked": len(labs),
                             "all_pages_median_spread": float(np.median(spread)),
                             "subset_test": S.subset_mean_perm(spread, [l in C.RETOUCHED for l in labs])},
    }
    (C.RESULTS / "f1r_marks.json").write_text(json.dumps(out, indent=1))
    g = np.asarray(Image.open(PL.page_table()["f1r"]).convert("L"), dtype=np.float32)
    g = cv2.resize(g, (P["mask"].shape[1], P["mask"].shape[0]), interpolation=cv2.INTER_AREA)
    rgb = np.dstack([g, g, g])
    col = {1: (0, 0, 0), 2: (255, 140, 0), 3: (220, 0, 0), 4: (0, 90, 255), 5: (0, 170, 0)}
    for i, c in col.items():
        m = cls == i
        rgb[m] = 0.35 * rgb[m] + 0.65 * np.array(c, np.float32)
    (C.RESULTS / "examples").mkdir(exist_ok=True)
    Image.fromarray(rgb.astype(np.uint8)).save(C.RESULTS / "examples" / "f1r_marks.jpg", quality=85)
    print(json.dumps(out, indent=1))
