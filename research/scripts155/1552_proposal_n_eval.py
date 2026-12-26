#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 155 (Proposal N): visual similarity of items beside cross-folio repeating Pharma labels (see PREREG155).

Controls first (PC-JITTER, PC-PLANT, NC-RANDOM-LABELS); Voynich statistic only read if all pass.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import itertools
import json
import math
import pathlib
import time

import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = 300_000_000
cv2.setNumThreads(1)
ROOT = main_root()
WT = code_root()
SRC = ROOT / "library/manuscripts/voynich/source"
OUT = WT / "results155"
SZ = 350
NPERM = 10000
SEED = 155


# ------------------------------------------------------------------ descriptors
def to_lab(rgb):
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32) * np.array([100 / 255, 1, 1], np.float32) - np.array([0, 128, 128], np.float32)


def descriptor(rgb):
    """rgb uint8 SZxSZ -> dict(hist, hu, n_paint)."""
    lab = to_lab(rgb)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    valid = L > 25
    if valid.sum() < 1000:
        return dict(hist=np.zeros(144), hu=np.zeros(7), n_paint=0)
    Lv = L[valid]
    thr = np.percentile(Lv, 60)
    ref = valid & (L >= thr)
    L0, a0, b0 = np.median(L[ref]), np.median(a[ref]), np.median(b[ref])
    ink = (L - L0) < -28
    chroma = np.hypot(a - a0, b - b0)
    paint = valid & (~ink) & (chroma >= 9)
    paint = cv2.morphologyEx(paint.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    n = int(paint.sum())
    if n < 150:
        return dict(hist=np.zeros(144), hu=np.zeros(7), n_paint=n)
    h, _, _ = np.histogram2d((a - a0)[paint], (b - b0)[paint], bins=12, range=[[-30, 60], [-30, 60]])
    h = h.ravel() / h.sum()
    hu = cv2.HuMoments(cv2.moments(paint.astype(np.uint8), binaryImage=True)).ravel()
    hu = -np.sign(hu) * np.log10(np.abs(hu) + 1e-30)
    return dict(hist=h, hu=hu, n_paint=n)


def load_windows():
    spec = json.load(open(OUT / "windows_155.json"))
    items = spec["items"]
    cache = {}
    imgs = []
    for it in items:
        if it["scan"] not in cache:
            cache[it["scan"]] = Image.open(SRC / it["scan"]).convert("RGB")
        im = cache[it["scan"]]
        x0, y0, x1, y1 = it["box"]
        c = im.crop((x0, y0, x1, y1)).resize((SZ, SZ), Image.LANCZOS)
        imgs.append(np.asarray(c))
    return items, imgs


def jitter(rgb, rng):
    """Shift +-60px(of 700 => +-30 of 350), scale 0.9-1.1, rotation +-5deg, brightness/colour jitter."""
    s = rng.uniform(0.9, 1.1)
    ang = rng.uniform(-5, 5)
    tx, ty = rng.uniform(-30, 30, 2)
    M = cv2.getRotationMatrix2D((SZ / 2, SZ / 2), ang, s)
    M[:, 2] += (tx, ty)
    out = cv2.warpAffine(rgb, M, (SZ, SZ), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    gain = rng.uniform(0.92, 1.08, 3)
    bias = rng.uniform(-6, 6)
    return np.clip(out.astype(np.float32) * gain + bias, 0, 255).astype(np.uint8)


def sim_color(da, db):
    if da["n_paint"] < 150 or db["n_paint"] < 150:
        return 0.0
    return float(np.sum(np.sqrt(da["hist"] * db["hist"])))


def sim_shape(da, db):
    if da["n_paint"] < 150 or db["n_paint"] < 150:
        return -20.0
    return -float(np.linalg.norm(np.clip(da["hu"], -2, 12) - np.clip(db["hu"], -2, 12)))


def sim_mats(descs):
    n = len(descs)
    C = np.zeros((n, n))
    S = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            C[i, j] = sim_color(descs[i], descs[j])
            S[i, j] = sim_shape(descs[i], descs[j])
    return C, S


def zscore_over_pairs(M, pair_mask):
    v = M[pair_mask]
    return (M - v.mean()) / (v.std() + 1e-12)


def combined(C, S, pair_mask):
    return 0.5 * (zscore_over_pairs(C, pair_mask) + zscore_over_pairs(S, pair_mask))


# ------------------------------------------------------------------ permutation test
def stat_from(M, labels, pair_mask):
    """mean(sim | same label, pair_mask) - mean(sim | different label, pair_mask)."""
    same = labels[:, None] == labels[None, :]
    iu = np.triu(np.ones_like(M, bool), 1) & pair_mask
    s = M[iu & same]
    d = M[iu & ~same]
    if len(s) == 0 or len(d) == 0:
        return float("nan")
    return float(s.mean() - d.mean())


def within_page_perm_null(M, labels, pages, pair_mask, nperm, rng):
    page_idx = collections.defaultdict(list)
    for i, p in enumerate(pages):
        page_idx[p].append(i)
    groups = [np.array(v) for v in page_idx.values() if len(v) > 1]
    obs = stat_from(M, labels, pair_mask)
    null = np.zeros(nperm)
    for k in range(nperm):
        lab = labels.copy()
        for g in groups:
            lab[g] = labels[rng.permutation(g)]
        null[k] = stat_from(M, lab, pair_mask)
    p = float((1 + np.sum(null >= obs)) / (nperm + 1))
    return dict(obs=round(obs, 4), null_mean=round(float(null.mean()), 4), null_sd=round(float(null.std()), 4),
                z=round((obs - float(null.mean())) / (float(null.std()) + 1e-12), 3), p=round(p, 5))


def holm(ps):
    order = np.argsort(ps)
    m = len(ps)
    out = [0.0] * m
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i]))
        out[i] = run
    return out


def run_test(descs, labels, pages, leaves, nperm, rng, exclude_leaf=False):
    n = len(descs)
    C, S = sim_mats(descs)
    page_a = np.array(pages)
    cross = page_a[:, None] != page_a[None, :]
    if exclude_leaf:
        leaf_a = np.array(leaves)
        cross = cross & (leaf_a[:, None] != leaf_a[None, :])
    G = combined(C, S, cross)
    res = {}
    for name, M in (("color", C), ("shape", S), ("combined", G)):
        res[name] = within_page_perm_null(M, labels, pages, cross, nperm, rng)
    hp = holm([res[k]["p"] for k in ("color", "shape", "combined")])
    for k, p in zip(("color", "shape", "combined"), hp):
        res[k]["p_holm"] = round(p, 5)
    return res


def leaf_of(page):
    import re
    m = re.match(r"f(\d+)", page)
    return m.group(1)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    items, imgs = load_windows()
    labels = np.array([it["label"] for it in items])
    pages = [it["page"] for it in items]
    leaves = [leaf_of(p) for p in pages]
    descs = [descriptor(im) for im in imgs]
    print("n_paint per window:", [d["n_paint"] for d in descs])
    n = len(items)
    cross = np.array(pages)[:, None] != np.array(pages)[None, :]
    same = labels[:, None] == labels[None, :]
    iu = np.triu(np.ones((n, n), bool), 1)
    n_same_pairs = int((iu & same & cross).sum())
    n_diff_pairs = int((iu & ~same & cross).sum())
    print(f"cross-folio pairs: same-label={n_same_pairs}, different-label={n_diff_pairs}")

    # ---- Control 1: PC-JITTER
    jit_descs = [descriptor(jitter(im, rng)) for im in imgs]
    Cj = np.zeros((n, n))
    Sj = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            Cj[i, j] = sim_color(descs[i], jit_descs[j])
            Sj[i, j] = sim_shape(descs[i], jit_descs[j])
    allpairs = np.ones((n, n), bool)
    Gj = 0.5 * (zscore_over_pairs(Cj, allpairs) + zscore_over_pairs(Sj, allpairs))
    aucs = []
    for i in range(n):
        others = np.delete(Gj[i], i)
        aucs.append(float(np.mean(Gj[i, i] > others) + 0.5 * np.mean(Gj[i, i] == others)))
    auc_jit = float(np.mean(aucs))
    pc_jit = dict(auc=round(auc_jit, 4), per_window_auc_min=round(min(aucs), 4), passed=bool(auc_jit >= 0.90))
    print("PC-JITTER:", pc_jit)

    # ---- Control 2: PC-PLANT
    uniq = sorted(set(labels))
    groups = {u: [i for i in range(n) if labels[i] == u] for u in uniq}
    hits = 0
    reps = 20
    plant_ps = []
    for r in range(reps):
        rr = np.random.default_rng(SEED + 1000 + r)
        chosen = rr.choice(len(uniq), 5, replace=False)
        descs_p = list(descs)
        for ci in chosen:
            g = groups[uniq[ci]]
            base = imgs[g[0]]
            for j in g[1:]:
                descs_p[j] = descriptor(jitter(base, rr))
        res = run_test(descs_p, labels, pages, leaves, 500, rr)
        plant_ps.append(res["combined"]["p"])
        hits += res["combined"]["p"] < 0.05
    pc_plant = dict(power=round(hits / reps, 3), median_p=round(float(np.median(plant_ps)), 4), passed=bool(hits / reps >= 0.80))
    print("PC-PLANT:", pc_plant)

    # ---- Control 3: NC-RANDOM-LABELS
    sizes = [len(g) for g in groups.values()]
    fp = 0
    nc_ps = []
    for r in range(30):
        rr = np.random.default_rng(SEED + 5000 + r)
        perm = rr.permutation(n)
        lab = np.empty(n, dtype=object)
        k = 0
        for gi, s in enumerate(sizes):
            for idx in perm[k:k + s]:
                lab[idx] = f"g{gi}"
            k += s
        res = run_test(descs, lab.astype(str), pages, leaves, 1000, rr)
        nc_ps.append(res["combined"]["p"])
        fp += res["combined"]["p"] < 0.05
    nc = dict(false_rejection_rate=round(fp / 30, 4), p_quantiles=[round(float(np.percentile(nc_ps, q)), 3) for q in (10, 50, 90)], passed=bool(fp / 30 <= 0.10))
    print("NC-RANDOM-LABELS:", nc)

    all_pass = bool(pc_jit["passed"] and pc_plant["passed"] and nc["passed"])
    ctrl = dict(all_passed=all_pass, pc_jitter=pc_jit, pc_plant=pc_plant, nc_random_labels=nc, n_same_pairs=n_same_pairs, n_diff_pairs=n_diff_pairs)
    (OUT / "controls_155.json").write_text(json.dumps(ctrl, indent=1))
    if not all_pass:
        raise RuntimeError("Round 155 controls FAILED; refusing to read Voynich statistic")
    print("=== ALL CONTROLS PASS ===")

    # ---- Voynich statistic
    prim = run_test(descs, labels, pages, leaves, NPERM, np.random.default_rng(SEED + 1))
    sens = run_test(descs, labels, pages, leaves, NPERM, np.random.default_rng(SEED + 2), exclude_leaf=True)
    print("PRIMARY:", json.dumps(prim))
    print("NO-SAME-LEAF:", json.dumps(sens))

    # per-label breakdown (descriptive): mean combined sim of same-label pairs vs. different-label mean
    C, S = sim_mats(descs)
    G = combined(C, S, cross)
    d_mean = float(G[iu & ~same & cross].mean())
    per_label = {}
    for u, g in groups.items():
        vals = [G[i, j] for i, j in itertools.combinations(g, 2) if pages[i] != pages[j]]
        if vals:
            per_label[u] = dict(n_pairs=len(vals), mean_sim_z=round(float(np.mean(vals)), 3), minus_diff_mean=round(float(np.mean(vals)) - d_mean, 3),
                                loci=[items[i]["locus"] for i in g])
    # rank of each same-label pair among the other cross-folio partners of one member (descriptive)
    ranks = []
    for u, g in groups.items():
        for i, j in itertools.combinations(g, 2):
            if pages[i] == pages[j]:
                continue
            for a, b in ((i, j), (j, i)):
                cand = [k for k in range(n) if pages[k] != pages[a]]
                order = sorted(cand, key=lambda k: -G[a, k])
                ranks.append((order.index(b) + 1, len(cand)))
    mean_pct = float(np.mean([(r - 0.5) / m for r, m in ranks]))

    any_sig = any(prim[k]["p_holm"] < 0.05 and prim[k]["obs"] > 0 for k in ("color", "shape", "combined"))
    sens_pos = any(sens[k]["obs"] > 0 for k in ("color", "shape", "combined") if prim[k]["p_holm"] < 0.05)
    verdict = "SAME_LABEL_ITEMS_VISUALLY_SIMILAR" if (any_sig and sens_pos) else "NULL_NO_VISUAL_SIMILARITY"
    out = dict(round="155_wave4b_proposal_n_pharma_label_visuals", verdict=verdict, controls=ctrl, primary=prim, no_same_leaf=sens,
               per_label=per_label, mean_rank_percentile_of_same_label_partner=round(mean_pct, 4), n_ranked_partner_lookups=len(ranks),
               n_paint_px=[d["n_paint"] for d in descs], items=items, elapsed_sec=round(time.time() - t0, 1))
    (OUT / "eval_155.json").write_text(json.dumps(out, indent=1))
    print("VERDICT:", verdict, "| mean rank percentile of same-label partner:", round(mean_pct, 3), "(0.5 = chance, lower = better)")
    make_figures(items, imgs, per_label, prim, sens, ctrl, G, labels, pages, cross)


def make_figures(items, imgs, per_label, prim, sens, ctrl, G, labels, pages, cross):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(items)
    # Figure 1: same-label pair sheet
    pairs = []
    for u in sorted(set(labels)):
        g = [i for i in range(n) if labels[i] == u]
        for i, j in itertools.combinations(g, 2):
            if pages[i] != pages[j]:
                pairs.append((u, i, j))
    cols = 4
    rows = math.ceil(len(pairs) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 4.6, rows * 2.5), dpi=110)
    axes = np.array(axes).reshape(rows, cols)
    for ax in axes.ravel():
        ax.axis("off")
    for k, (u, i, j) in enumerate(pairs):
        ax = axes[k // cols, k % cols]
        ax.imshow(np.concatenate([imgs[i], np.full((SZ, 8, 3), 255, np.uint8), imgs[j]], axis=1))
        ax.set_title(f"{u}  {items[i]['locus']} | {items[j]['locus']}   sim_z={G[i, j]:+.2f}", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "same_label_pairs_155.jpg", dpi=110)
    plt.close(fig)

    # Figure 2: summary
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), dpi=140)
    names = list(per_label)
    vals = [per_label[u]["minus_diff_mean"] for u in names]
    a1.barh(range(len(names)), vals, color=["#2a9d8f" if v > 0 else "#c1121f" for v in vals])
    a1.set_yticks(range(len(names)))
    a1.set_yticklabels([f"{u} (n={per_label[u]['n_pairs']})" for u in names], fontsize=9)
    a1.axvline(0, color="k", lw=0.8)
    a1.set_xlabel("same-label pair similarity minus mean different-label similarity (z)")
    a1.set_title("Panel A: per-label visual similarity (descriptive)", fontsize=10.5, fontweight="bold")
    keys = ["color", "shape", "combined"]
    obs = [prim[k]["obs"] for k in keys]
    sd = [prim[k]["null_sd"] for k in keys]
    nm = [prim[k]["null_mean"] for k in keys]
    x = np.arange(3)
    a2.bar(x - 0.18, obs, 0.36, color="#e76f51", label="observed S")
    a2.bar(x + 0.18, nm, 0.36, yerr=[1.96 * s for s in sd], color="#8d99ae", label="within-folio permutation null (95%)")
    a2.set_xticks(x)
    a2.set_xticklabels([f"{k}\np_holm={prim[k]['p_holm']:.3f}" for k in keys])
    a2.set_title("Panel B: same-label minus different-label similarity", fontsize=10.5, fontweight="bold")
    a2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "proposal_n_pharma_label_visuals_155.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
