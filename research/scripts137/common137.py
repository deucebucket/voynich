#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 137 shared utilities for #165:
  - Arm 1: Cross-section label vocabulary reuse (pharma <-> zodiac + all 10 section pairs)
  - Arm 2: f1r red V-marks vs Latin A..Z, pre-1450 Hudd V/W/U/M marks, and pre-1450 Rziha marks
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import json
import math
import pathlib
import sys
import cv2
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results137"
RES.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(WT / "scripts130"))
sys.path.insert(0, str(WT / "scripts24"))
import common130 as C130  # noqa: E402
import paintlib24 as P24  # noqa: E402

SECTIONS5 = ["pharmaceutical", "zodiac", "cosmological", "astronomical", "biological"]

F1R_BOXES = {
    "A_top_V": (500, 940, 860, 1120),
    "B_low_V": (500, 1440, 700, 1600),
    "C_s_mark": (520, 1300, 660, 1440),
    "D_top_right": (2380, 400, 2600, 620),
}


def load_label_and_running_data(min_len=2):
    """Load label tokens per section/page and running-paragraph corpus frequencies."""
    sec_toks = collections.defaultdict(list)
    sec_pages = collections.defaultdict(lambda: collections.defaultdict(list))
    run_cnt = collections.Counter()
    run_page_df = collections.defaultdict(set)

    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            w = r["word"]
            lt = r.get("locus_type") or ""
            pg = r["page_id"]
            sec = r.get("section") or "?"
            if len(lt) >= 2 and lt[1] == "P":
                run_cnt[w] += 1
                run_page_df[w].add(pg)
            elif len(lt) >= 2 and lt[1] == "L" and sec in SECTIONS5:
                if len(w) >= min_len:
                    sec_toks[sec].append(w)
                    sec_pages[sec][pg].append(w)

    n_run_pages = max(1, len({pg for s in run_page_df.values() for pg in s}))
    idf = {w: math.log((n_run_pages + 1.0) / (len(pgs) + 1.0)) for w, pgs in run_page_df.items()}
    default_idf = math.log(n_run_pages + 1.0)
    return sec_toks, sec_pages, run_cnt, idf, default_idf


def pair_overlap_stats(toks_a, toks_b, run_cnt, idf, default_idf):
    va, vb = set(toks_a), set(toks_b)
    inter = va & vb
    union = va | vb
    idf_sum = sum(idf.get(w, default_idf) for w in inter)
    rare_shared = sum(1 for w in inter if run_cnt[w] <= 2)
    return {
        "n_shared_types": len(inter),
        "jaccard": len(inter) / max(1, len(union)),
        "idf_overlap": idf_sum,
        "rare_shared": rare_shared,
        "shared_words": sorted(inter),
    }


def extract_f1r_red_masks():
    """Extract binary masks of the 4 f1r red marks using paintlib24 RED classifier (matching Round 26)."""
    rgb = P24.load_rgb(MAIN_REPO / "library" / "manuscripts" / "voynich" / "source" / "0003-f1r.jpg")
    r = P24.classify(rgb)
    red = (r["cls"] == P24.RED).astype(np.uint8)
    masks = {}
    for name, (x0, y0, x1, y1) in F1R_BOXES.items():
        # paintlib24 loads at half resolution
        sub = red[y0 // 2:y1 // 2, x0 // 2:x1 // 2].copy()
        sub = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        # Keep non-tiny connected components (>= 25 px) to drop specks
        n, lab, st, _ = cv2.connectedComponentsWithStats(sub, 8)
        clean = np.zeros_like(sub)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= 25:
                clean[lab == i] = 1
        if clean.sum() == 0:
            clean = sub
        masks[name] = (clean > 0)
    return masks


def png_to_mask(path):
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    if im.ndim == 3 and im.shape[2] == 4:
        alpha = im[:, :, 3]
        if (alpha < 128).any():
            m = alpha > 128
        else:
            gray = cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2GRAY)
            m = gray < 180
    elif im.ndim == 3:
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        m = gray < 180
    else:
        m = im < 180
    if m.sum() == 0:
        return None
    return m


def auc_lower_is_better(pos_dists, neg_dists):
    """Mann-Whitney AUC where smaller distance is better (1.0 = all positives closer than all negatives)."""
    pos = np.asarray(pos_dists, dtype=np.float64)
    neg = np.asarray(neg_dists, dtype=np.float64)
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    # Vectorized pairwise comparison
    cmp = (pos[:, None] < neg[None, :]).astype(np.float64) + 0.5 * (pos[:, None] == neg[None, :]).astype(np.float64)
    return float(cmp.mean())


def perm_p_auc(pos_dists, neg_dists, n_perm=5000, seed=13701):
    rng = np.random.default_rng(seed)
    obs = auc_lower_is_better(pos_dists, neg_dists)
    all_d = np.concatenate([pos_dists, neg_dists])
    np_len = len(pos_dists)
    ge = 0
    for _ in range(n_perm):
        p = rng.permutation(all_d)
        if auc_lower_is_better(p[:np_len], p[np_len:]) >= obs - 1e-12:
            ge += 1
    return obs, float((1 + ge) / (n_perm + 1))


def holm_pvals(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        out[i] = min(1.0, max(prev, pvals[i] * (m - rank)))
        prev = out[i]
    return out
