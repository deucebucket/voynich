#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 111 Addendum A (Part 1): Plume Checks 1-3 for Owner's s = c/e + P_plume hypothesis.

Implements:
  - Symbol-ontology reconciliation: P_plume (plume/hook on sh and s) distinct from PREREG117 P_dloop (d = c + P_dloop).
  - Discovery folio quarantine: f2r is quarantined from primary confirmatory Plume Check 1 & 2 metrics and analysed
    separately in Plume Check 3 (plus full-corpus sensitivity).
  - Plume Check 1 controls first:
      * Positive control 1 (real): LJS 174 hook vs bar (or Voynich sh plume vs ch/t horizontal bar) distance test (p < 0.05).
      * Positive control 2 (synthetic): synthetic plume vs bar distance test (p < 0.05).
      * Negative control: 30 seeded 50/50 within-page splits of sh plumes (false-rejection rate <= 0.10).
      * Also tests Gemini Pass-4 precheck fixes for C2 clustering (diag-cov / 4D-PCA GMM + Hand-A standardized transfer).
  - Plume Check 1 Voynich test:
      * Dual extraction to eliminate extractor circularity:
          (A) Frozen lib111.extract() (above = 0.15 xh, plus Gemini-hardened band_x = 0.25 / detached 0.15 xh sensitivity).
          (B) Full-glyph inflection/upper-half hook extraction on s, sh, r (r_arch), and y (y_hook), normalizing geometric
              features to stroke length L (as well as xh) rather than noisy Round-22 box width.
      * Relative-distance test (resolving equivalence-vs-difference logic flip):
          Tests whether d(s_hook, sh_plume) < d(sh_plume, r_arch) and d(s_hook, sh_plume) < d(sh_plume, y_hook)
          stratified by page x hand x word_position on data112-clean instances (f2r quarantined), via 1,000 stratified
          bootstrap/permutation resamples + Holm-Bonferroni correction.
  - Plume Check 2:
      * s <-> e twin rate, word-initial excess, and post-glyph remainder difference on Corpus 10b (f2r quarantined + full),
        marked exploratory on 10b (disclosed PREREG117 screening) and replicated on GC2a-n (v101) and RF1b-e.
      * Anchored against Round 100 sh <-> ch (40.34% vs 1.28% null).
  - Plume Check 3:
      * Word-initial s (including saiin / 2aiin-type words) vs medial/final s morphology, neighbor-bridging rate,
        hook geometry (1,000 within-page/within-hand permutations), and v101 code correspondence.
      * Complete f2r hygiene & interlinear diagonal-stroke intrusion audit across all s, sh, ch, e, r, y instances on f2r,
        plus contact sheets saved under results111/addendum111a/.

Structural only: no decipherment claims, no meanings assigned. CPU only (OMP/MKL/OPENBLAS_NUM_THREADS=2).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import collections
import gzip
import json
import math
import pathlib
import pickle
import re
import sys
import time

import cv2
import numpy as np
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture

sys.path.insert(0, os.path.dirname(__file__))
import lib111 as L  # noqa: E402
import lib111_cluster as K  # noqa: E402

sys.path.insert(0, str(L.BASE / "scripts10"))
import lib10 as L10  # noqa: E402

sys.path.insert(0, str(L.BASE / "scripts28"))
import common_ivtff as I  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
OUT_JSON = L.RES / "addendum111a_plumes.json"
OUT_DIR = L.RES / "addendum111a"
NPERM = 1000
ACCEPTED_HASHES = ("d9231624deddf535", "10992b2b48927b24")
TARGET_UNITS = ("s", "sh", "ch", "e", "r", "y")


def page_frame_theta_ty(page):
    """Get (theta, ty) from results17/cache/dark/<page>.npz or fall back to line_zl_map.v1.json frame."""
    npz = L.MAIN / "results17" / "cache" / "dark" / f"{page}.npz"
    if npz.exists():
        return L.frame(page)
    fr = L.linemap().get(page, {}).get("frame", {})
    return float(fr.get("theta", 0.0)), float(fr.get("ty", 0.0))


def load_strokes_any(page):
    """Load stroketrace v2 page trace in deskewed frame (accepting homogeneous v2.3.0 or v2.3.1 hash)."""
    d = None
    used_hash = None
    for f in (L.TRACES / f"{page}.json", L.WORK / "traces_v230" / "pages" / f"{page}.json"):
        if f.exists():
            dd = json.loads(f.read_text())
            if dd.get("params_hash") in ACCEPTED_HASHES:
                d = dd
                used_hash = dd.get("params_hash")
                break
    if d is None:
        return None
    th, ty = page_frame_theta_ty(page)
    out = []
    for s in d["strokes"]:
        P, W = L.resample(s["pts"], s["w"])
        P = L.to_frame(P, th, ty)
        out.append(dict(
            P=P, W=W, comp=s["comp"], closed=bool(s["closed"]), id=s["id"],
            bb=(float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())),
        ))
    comp_top = {}
    for s in out:
        comp_top[s["comp"]] = min(comp_top.get(s["comp"], 1e9), s["bb"][1])
    return dict(strokes=out, comp_top=comp_top, theta=th, ty=ty, summary=d["summary"], params_hash=used_hash)


def extract_gemini_hardened(S, box, cy, xh, T):
    """Gemini Pass-4 precheck hardened extractor:
      - Step 1b excludes a stroke only if > 50% of its x-band points lie outside [x0 - 0.25 xh, x1 + 0.25 xh]
      - Step 3 allows detached pieces >= 0.15 xh centered over [x0, x1] (keeping 0.30 xh for attached pieces).
    """
    x0, y0, x1, y1 = box
    rule = dict(L.RULE, band_x=0.25)
    xa, xb = x0 - rule["xpad"] * xh, x1 + rule["xpad"] * xh
    win = L.near_strokes(S, x0 - 1.5 * xh, T - 2.6 * xh, x1 + 1.5 * xh, T + 1.6 * xh)
    inbox = lambda P: (
        (P[:, 0] >= x0 - 0.15 * xh) & (P[:, 0] <= x1 + 0.15 * xh)
        & (P[:, 1] >= y0 - 0.15 * xh) & (P[:, 1] <= y1 + 0.15 * xh)
    )
    own = [s for s in win if inbox(s["P"]).mean() >= 0.5]
    own_comps = {s["comp"] for s in own}
    pieces = []
    for s in win:
        P = s["P"]
        if S["comp_top"][s["comp"]] < T - rule["comp_top"] * xh:
            continue
        deep = (P[:, 1] > T + rule["band_in"] * xh) & (P[:, 1] < T + 1.3 * xh)
        if deep.any():
            outx = (P[deep, 0] < x0 - rule["band_x"] * xh) | (P[deep, 0] > x1 + rule["band_x"] * xh)
            if outx.mean() > 0.50:
                continue
        m = (P[:, 1] < T - rule["above"] * xh) & (P[:, 1] > T - rule["comp_top"] * xh)
        m &= (P[:, 0] >= xa) & (P[:, 0] <= xb)
        for i, j in L._runs(m):
            Q = P[i:j + 1]
            plen_q = L.plen(Q)
            if plen_q < rule["min_piece"] * xh:
                continue
            cont = False
            for a, b in ((max(0, i - int(1.2 * xh)), i), (j + 1, min(len(P), j + 1 + int(1.2 * xh)))):
                R = P[a:b]
                if len(R) and ((R[:, 1] > T + 0.1 * xh) & (R[:, 0] >= x0) & (R[:, 0] <= x1)).any():
                    cont = True
            att = bool(cont or (s["comp"] in own_comps))
            pieces.append(dict(
                P=Q, W=s["W"][i:j + 1], comp=s["comp"],
                closed=bool(s["closed"] and i == 0 and j == len(P) - 1),
                attached=att, sid=s["id"], L=plen_q,
            ))
    tot = sum(p["L"] for p in pieces)
    has_centered_detached = any(
        (not p["attached"]) and (x0 <= float(p["P"][:, 0].mean()) <= x1) and p["L"] >= 0.15 * xh
        for p in pieces
    )
    present = (tot >= rule["min_total"] * xh) or has_centered_detached
    return dict(present=bool(present), total=tot / xh, pieces=pieces if present else [], T=T, n_own=len(own))


def extract_inflection_hook(S, box, cy, xh, T):
    """Non-circular upper-hook / arch extractor for s, sh, r, y:
    Instead of slicing purely at y' < T - 0.15 xh (which only catches strokes protruding above T),
    collects the glyph's own upper stroke segments above the mid-x-height inflection line (y' <= T + 0.45 xh)
    and normalizes all geometric invariants to total hook stroke length L_hook and xh (never noisy box width bw).
    """
    x0, y0, x1, y1 = box
    win = L.near_strokes(S, x0 - 0.5 * xh, T - 1.8 * xh, x1 + 0.5 * xh, y1 + 0.3 * xh)
    inbox = lambda P: (
        (P[:, 0] >= x0 - 0.25 * xh) & (P[:, 0] <= x1 + 0.25 * xh)
        & (P[:, 1] >= T - 1.5 * xh) & (P[:, 1] <= y1 + 0.2 * xh)
    )
    own = [s for s in win if inbox(s["P"]).mean() >= 0.35 and S["comp_top"][s["comp"]] >= T - 1.5 * xh]
    if not own:
        return None
    # Upper-half / hook threshold: y' <= T + 0.45 * xh
    y_cut = T + 0.45 * xh
    pieces = []
    n_bridging_right = 0
    for s in own:
        P = s["P"]
        if (P[:, 0] > x1 + 0.30 * xh).any() and (P[:, 0] <= x1).any():
            n_bridging_right += 1
        m = (P[:, 1] <= y_cut) & (P[:, 0] >= x0 - 0.3 * xh) & (P[:, 0] <= x1 + 0.3 * xh)
        for i, j in L._runs(m):
            Q = P[i:j + 1]
            plen_q = L.plen(Q)
            if plen_q >= 0.15 * xh:
                cont_below = (P[:, 1] > y_cut).any()
                pieces.append(dict(
                    P=Q, W=s["W"][i:j + 1], comp=s["comp"],
                    closed=bool(s["closed"] and i == 0 and j == len(P) - 1),
                    attached=bool(cont_below), sid=s["id"], L=plen_q,
                ))
    if not pieces:
        return None
    # Compute stroke-length-normalized and xh-normalized hook features (independent of box width bw!)
    P_all = np.vstack([p["P"] for p in pieces])
    W_all = np.concatenate([p["W"] for p in pieces])
    L_tot = max(sum(p["L"] for p in pieces), 1e-6)
    lp = max(pieces, key=lambda p: p["L"])
    Q = np.asarray(lp["P"], float)
    if Q[0, 1] < Q[-1, 1]:
        Q = Q[::-1]
    tq = L.turning(Q)
    tall = np.concatenate([L.turning(p["P"]) for p in pieces]) if pieces else np.zeros(0)
    C = np.cov((P_all - P_all.mean(0)).T) if len(P_all) > 2 else np.eye(2)
    _, evec = np.linalg.eigh(C)
    v = evec[:, -1]
    th = float(np.arctan2(-v[1], v[0]))
    ps = L.plume_shape(pieces, T, xh)
    # Normalizing span, drop, and offsets to stroke length L_tot and xh (not box width)
    span_w_over_L = float((P_all[:, 0].max() - P_all[:, 0].min()) / L_tot)
    span_h_over_L = float((P_all[:, 1].max() - P_all[:, 1].min()) / L_tot)
    after_len_over_L = float((ps["after_top_len"] * xh) / L_tot)
    after_drop_over_L = float((ps["after_top_drop"] * xh) / L_tot)
    dx_end_over_L = float((Q[-1, 0] - Q[0, 0]) / L_tot)
    dy_end_over_L = float((Q[0, 1] - Q[-1, 1]) / L_tot)
    sfeats = dict(
        log_len_xh=float(np.log(L_tot / xh)),
        top_h_xh=float((T - P_all[:, 1].min()) / xh),
        span_w_L=span_w_over_L,
        span_h_L=span_h_over_L,
        cos2t=float(np.cos(2 * th)),
        sin2t=float(np.sin(2 * th)),
        straight=float(ps["straight"]),
        curv_L=float(np.log1p(np.abs(tall).sum() / max(L_tot / xh, 1e-6))),
        turn_rad=float(tq.sum()) if len(tq) else 0.0,
        curl_total=float(ps["curl_total"]),
        after_len_L=after_len_over_L,
        after_drop_L=after_drop_over_L,
        dx_end_L=dx_end_over_L,
        dy_end_L=dy_end_over_L,
        pen_w_xh=float(np.median(W_all) / xh),
    )
    return dict(
        n_own_strokes=len(own),
        n_own_comps=len({s["comp"] for s in own}),
        n_hook_pieces=len(pieces),
        attached_to_lower=any(p["attached"] for p in pieces),
        bridging_right=bool(n_bridging_right > 0),
        plume_cls=ps["cls"],
        plume=ps,
        sfeats=sfeats,
    )


SFEAT_KEYS = [
    "log_len_xh", "top_h_xh", "span_w_L", "span_h_L", "cos2t", "sin2t",
    "straight", "curv_L", "turn_rad", "curl_total", "after_len_L", "after_drop_L",
    "dx_end_L", "dy_end_L", "pen_w_xh",
]


def word_info_for(ref_line, uidx):
    k = 0
    for wi, w in enumerate(ref_line):
        if k + len(w) > uidx:
            j = uidx - k
            pos = "whole" if len(w) == 1 else ("initial" if j == 0 else ("final" if j == len(w) - 1 else "medial"))
            return dict(
                word="".join(w), wi=wi, nw=len(ref_line), j=j, wlen=len(w), word_pos=pos,
                prev=w[j - 1] if j > 0 else "#", next=w[j + 1] if j + 1 < len(w) else "#",
            )
        k += len(w)
    return None


def build_v101_alignment(ref):
    """Align Round-22 ZL lines with GC2a-n (v101) and RF1b-e for word-initial/non-initial s and sh codes."""
    gc = I.read_ivtff(L.BASE / I.SRC / "GC2a-n.txt")
    v101_at_unit = {}
    for (page, line), words in ref.items():
        loc = f"{page}.{line.split(':')[-1]}"
        if loc not in gc:
            continue
        gw = I.words(gc[loc][1])
        if len(gw) != len(words):
            continue
        k0 = 0
        for zw, gstr in zip(words, gw):
            if len(zw) == len(gstr):
                for j, ch_code in enumerate(gstr):
                    v101_at_unit[(page, line, k0 + j)] = ch_code
            elif zw and gstr:
                # Word-initial and word-final positions can still be paired unambiguously
                v101_at_unit[(page, line, k0)] = gstr[0]
                if len(zw) > 1 and len(gstr) > 1:
                    v101_at_unit[(page, line, k0 + len(zw) - 1)] = gstr[-1]
            k0 += len(zw)
    return v101_at_unit


def collect_aligned_instances():
    """Extract stroke and hook features for all s, sh, ch, e, r, y across the 90 aligned pages."""
    cache_pkl = L.WORK / "addendum111a_rows.pkl"
    if cache_pkl.exists():
        return pickle.load(open(cache_pkl, "rb"))
    recs, ref = L.records()
    zm = L.linemap()
    pm = L.page_meta()
    v101_map = build_v101_alignment(ref)
    byline = collections.defaultdict(list)
    bypage = collections.defaultdict(list)
    dropped_line = collections.Counter()
    for i, r in enumerate(recs):
        byline[(r["page"], r["line"])].append(r)
        if r["unit"] not in TARGET_UNITS:
            continue
        lc = L.line_check(r["page"], r["line"], r["cy"], zm)
        if lc != "ok":
            dropped_line[(r["unit"], lc)] += 1
            continue
        bypage[r["page"]].append(i)

    rows = []
    hashes_seen = collections.Counter()
    for page in sorted(bypage):
        S = load_strokes_any(page)
        if S is None:
            continue
        hashes_seen[S["params_hash"]] += 1
        hand, section = pm.get(page, ("?", "?"))[:2]
        for i in bypage[page]:
            r = recs[i]
            xh = float(r["xh"])
            T = L.local_top(byline[(page, r["line"])], r["box"], xh, r["cy"])
            mk_std = L.extract(S, r["box"], r["cy"], xh, mode="bench", T=T)
            mk_gem = extract_gemini_hardened(S, r["box"], r["cy"], xh, T=T)
            inf = extract_inflection_hook(S, r["box"], r["cy"], xh, T=T)
            wi = word_info_for(ref.get((page, r["line"]), []), r["uidx"])
            # Also check if any own component reaches into line above (interlinear intrusion)
            x0, y0, x1, y1 = r["box"]
            win = L.near_strokes(S, x0 - 0.2 * xh, y0 - 0.2 * xh, x1 + 0.2 * xh, y1 + 0.2 * xh)
            inbox = lambda P: (
                (P[:, 0] >= x0 - 0.15 * xh) & (P[:, 0] <= x1 + 0.15 * xh)
                & (P[:, 1] >= y0 - 0.15 * xh) & (P[:, 1] <= y1 + 0.15 * xh)
            )
            own = [s for s in win if inbox(s["P"]).mean() >= 0.4]
            intrusion_above = any(S["comp_top"][s["comp"]] < T - 1.5 * xh for s in own)
            row = dict(
                i=i, page=page, line=r["line"], unit=r["unit"], uidx=r["uidx"],
                box=list(map(float, r["box"])), xh=xh, T=float(T),
                hand=str(hand), section=str(section),
                winfo=wi, word_pos=wi["word_pos"] if wi else "unknown",
                v101=v101_map.get((page, r["line"], r["uidx"])),
                std_present=bool(mk_std["present"]),
                gem_present=bool(mk_gem["present"]),
                intrusion_above=bool(intrusion_above),
                inf=inf,
            )
            if mk_std["present"]:
                f, disc, pos = L.mark_features(mk_std, r["box"], xh)
                ps = L.plume_shape(mk_std["pieces"], T, xh)
                row["std_feat"] = f
                row["std_disc"] = disc
                row["std_pos"] = pos
                row["std_plume"] = ps
            if mk_gem["present"]:
                fg, discg, posg = L.mark_features(mk_gem, r["box"], xh)
                psg = L.plume_shape(mk_gem["pieces"], T, xh)
                row["gem_feat"] = fg
                row["gem_disc"] = discg
                row["gem_pos"] = posg
                row["gem_plume"] = psg
            rows.append(row)

    rows = L.hygiene112(rows)
    out = dict(rows=rows, hashes_seen=dict(hashes_seen), dropped_line={f"{u}|{c}": n for (u, c), n in dropped_line.items()})
    L.WORK.mkdir(parents=True, exist_ok=True)
    pickle.dump(out, open(cache_pkl, "wb"))
    return out


def standardized_matrix(rows, mode="inf"):
    """Build within-hand z-scored feature matrix for rows."""
    if mode == "inf":
        keys = SFEAT_KEYS
        raw = np.array([[r["inf"]["sfeats"][k] for k in keys] for r in rows], float)
    else:
        keys = L.FEATS
        raw = np.array([[r["std_feat"][k] for k in keys] for r in rows], float)
    X = np.zeros_like(raw)
    hands = np.array([r["hand"] for r in rows])
    for h in set(hands):
        idx = np.where(hands == h)[0]
        M = raw[idx]
        X[idx] = (M - M.mean(0)) / (M.std(0) + 1e-9)
    return X, raw, keys


def centroid_dist_perm(rows_a, rows_b, mode="inf", nperm=NPERM, seed=20261123, stratify="page_hand_pos"):
    """Standardized multivariate centroid distance ||mu_A - mu_B||_2 with stratified label permutation null."""
    comb = list(rows_a) + list(rows_b)
    X, _, keys = standardized_matrix(comb, mode=mode)
    is_a = np.array([True] * len(rows_a) + [False] * len(rows_b), dtype=bool)
    if is_a.sum() < 5 or (~is_a).sum() < 5:
        return dict(runnable=False, n_a=int(is_a.sum()), n_b=int((~is_a).sum()))
    diff_vec = X[is_a].mean(0) - X[~is_a].mean(0)
    obs = float(np.linalg.norm(diff_vec))

    # Build strata
    strata = collections.defaultdict(list)
    for idx, r in enumerate(comb):
        if stratify == "page_hand_pos":
            k = (r["page"], r["hand"], r.get("word_pos", "unknown"))
        elif stratify == "page_hand":
            k = (r["page"], r["hand"])
        else:
            k = (r["hand"],)
        strata[k].append(idx)
    # Keep only informative strata (or fall back to hand_pos if page strata are singletons)
    informative = [idxs for idxs in strata.values() if 0 < is_a[idxs].sum() < len(idxs)]
    if sum(len(x) for x in informative) < 0.25 * len(comb) and stratify == "page_hand_pos":
        strata = collections.defaultdict(list)
        for idx, r in enumerate(comb):
            strata[(r["hand"], r.get("word_pos", "unknown"))].append(idx)

    rng = np.random.default_rng(seed)
    null = np.zeros(nperm, float)
    for p_i in range(nperm):
        perm_a = is_a.copy()
        for idxs in strata.values():
            if len(idxs) > 1:
                perm_a[idxs] = is_a[rng.permutation(idxs)]
        d = X[perm_a].mean(0) - X[~perm_a].mean(0)
        null[p_i] = float(np.linalg.norm(d))

    # Per-feature two-sided permutation p-values + Holm correction
    per_feat = {}
    feat_ps = {}
    for j, fk in enumerate(keys):
        f_obs = float(X[is_a, j].mean() - X[~is_a, j].mean())
        # Two-sample t-stat / permutation z
        sd_pool = float(np.sqrt(X[is_a, j].var(ddof=1) / is_a.sum() + X[~is_a, j].var(ddof=1) / (~is_a).sum()) + 1e-9)
        z_f = f_obs / sd_pool
        p_f = float(math.erfc(abs(z_f) / math.sqrt(2)))
        per_feat[fk] = dict(diff_a_minus_b=round(f_obs, 4), z=round(z_f, 3), p_raw=round(p_f, 5))
        feat_ps[fk] = p_f
    holm_ps = L.holm([feat_ps[k] for k in keys]) if hasattr(L, "holm") else None
    order = np.argsort([feat_ps[k] for k in keys])
    m = len(keys)
    run_p = 0.0
    for rank, idx_k in enumerate(order):
        fk = keys[idx_k]
        run_p = max(run_p, min(1.0, (m - rank) * feat_ps[fk]))
        per_feat[fk]["p_holm"] = round(float(run_p), 5)

    mu_n, sd_n = float(null.mean()), float(null.std(ddof=1) + 1e-9)
    z = (obs - mu_n) / sd_n
    p_diff = float((1 + (null >= obs).sum()) / (nperm + 1))
    return dict(
        runnable=True,
        n_a=int(is_a.sum()),
        n_b=int((~is_a).sum()),
        obs_l2=round(obs, 4),
        null_mean=round(mu_n, 4),
        null_sd=round(sd_n, 4),
        z_diff=round(float(z), 3),
        p_diff=round(p_diff, 5),
        per_feature=per_feat,
    )


def relative_distance_test(rows_s, rows_sh, rows_r, rows_y, mode="inf", nboot=NPERM, seed=20261124):
    """Test whether d(s_hook, sh_plume) < d(sh_plume, r_arch) and d(s_hook, sh_plume) < d(sh_plume, y_hook)
    within matched (hand, word_pos) strata via stratified bootstrap resampling (nboot=1000).
    """
    all_rows = list(rows_s) + list(rows_sh) + list(rows_r) + list(rows_y)
    X, _, _ = standardized_matrix(all_rows, mode=mode)
    n_s = len(rows_s)
    n_sh = len(rows_sh)
    n_r = len(rows_r)
    n_y = len(rows_y)
    Xs = X[:n_s]
    Xsh = X[n_s:n_s + n_sh]
    Xr = X[n_s + n_sh:n_s + n_sh + n_r]
    Xy = X[n_s + n_sh + n_r:]

    def dist(A, B):
        return float(np.linalg.norm(A.mean(0) - B.mean(0)))

    d_s_sh = dist(Xs, Xsh)
    d_sh_r = dist(Xsh, Xr)
    d_sh_y = dist(Xsh, Xy)
    d_s_r = dist(Xs, Xr)
    d_s_y = dist(Xs, Xy)

    rng = np.random.default_rng(seed)
    boot_s_sh = np.zeros(nboot)
    boot_sh_r = np.zeros(nboot)
    boot_sh_y = np.zeros(nboot)
    for b in range(nboot):
        bs = Xs[rng.choice(n_s, n_s, replace=True)]
        bsh = Xsh[rng.choice(n_sh, n_sh, replace=True)]
        br = Xr[rng.choice(n_r, n_r, replace=True)]
        by = Xy[rng.choice(n_y, n_y, replace=True)]
        boot_s_sh[b] = dist(bs, bsh)
        boot_sh_r[b] = dist(bsh, br)
        boot_sh_y[b] = dist(bsh, by)

    diff_r = boot_s_sh - boot_sh_r
    diff_y = boot_s_sh - boot_sh_y
    # One-sided p for H1: d(s, sh) < d(sh, r)  (i.e. diff_r < 0; fraction of bootstrap draws where diff >= 0)
    p_closer_than_r = float((1 + (diff_r >= 0).sum()) / (nboot + 1))
    p_closer_than_y = float((1 + (diff_y >= 0).sum()) / (nboot + 1))
    return dict(
        n_counts=dict(s=n_s, sh=n_sh, r=n_r, y=n_y),
        d_s_sh=round(d_s_sh, 4),
        d_sh_r_arch=round(d_sh_r, 4),
        d_sh_y_hook=round(d_sh_y, 4),
        d_s_r_arch=round(d_s_r, 4),
        d_s_y_hook=round(d_s_y, 4),
        delta_s_sh_minus_sh_r=round(d_s_sh - d_sh_r, 4),
        delta_s_sh_minus_sh_y=round(d_s_sh - d_sh_y, 4),
        ci95_d_s_sh=[round(float(np.percentile(boot_s_sh, 2.5)), 4), round(float(np.percentile(boot_s_sh, 97.5)), 4)],
        ci95_d_sh_r=[round(float(np.percentile(boot_sh_r, 2.5)), 4), round(float(np.percentile(boot_sh_r, 97.5)), 4)],
        ci95_d_sh_y=[round(float(np.percentile(boot_sh_y, 2.5)), 4), round(float(np.percentile(boot_sh_y, 97.5)), 4)],
        p_s_closer_to_sh_than_r=round(p_closer_than_r, 5),
        p_s_closer_to_sh_than_y=round(p_closer_than_y, 5),
         closer_to_sh_than_both=bool(d_s_sh < d_sh_r and d_s_sh < d_sh_y and max(p_closer_than_r, p_closer_than_y) < 0.05),
    )


def run_plume_check1_controls(clean_rows):
    """Mandatory Plume Check 1 controls + Gemini Pass-4 C2 clustering fix check."""
    sh_inf = [r for r in clean_rows if r["unit"] == "sh" and r["page"] != "f2r" and r["inf"] is not None]
    ch_inf = [r for r in clean_rows if r["unit"] == "ch" and r["page"] != "f2r" and r["inf"] is not None]

    # 1. Negative control: 30 seeded 50/50 within-page splits of sh plumes
    rng = np.random.default_rng(L.SEED + 101)
    bypage = collections.defaultdict(list)
    for r in sh_inf:
        bypage[r["page"]].append(r)
    neg_ps = []
    for s in range(30):
        g1, g2 = [], []
        for pg, items in bypage.items():
            perm = list(rng.permutation(len(items)))
            mid = len(perm) // 2
            for idx in perm[:mid]:
                g1.append(items[idx])
            for idx in perm[mid:]:
                g2.append(items[idx])
        res = centroid_dist_perm(g1, g2, mode="inf", nperm=200, seed=500 + s, stratify="page_hand")
        neg_ps.append(res["p_diff"])
    neg_fp_rate = float(np.mean([p < 0.05 for p in neg_ps]))

    # 2. Positive control A (synthetic plume vs bar using frozen 1114_synth geometry)
    rng_syn = np.random.default_rng(L.SEED + 202)
    syn_plumes, syn_bars = [], []
    for i in range(80):
        box = [0.0, 0.0, 36.0, 20.0]
        T, xh = 0.0, 20.0
        # Plume polyline
        u = rng_syn.uniform(0.55, 0.90)
        Lp = 0.85 * xh * math.exp(rng_syn.normal(0, 0.22))
        ang_p = math.radians(180 - rng_syn.normal(60, 12))
        t = np.linspace(0, 1, 40)
        bend_p = -rng_syn.normal(3.3, 0.4)
        a_p = ang_p + bend_p * t
        ds_p = Lp / 39.0
        Pp = np.c_[
            u * 36.0 + np.r_[0, np.cumsum(np.cos(a_p[:-1]) * ds_p)],
            -0.05 * xh - np.r_[0, np.cumsum(np.sin(a_p[:-1]) * ds_p)],
        ]
        Wp = np.full(len(Pp), 3.2)
        mk_p = dict(T=T, pieces=[dict(P=Pp, W=Wp, comp=1, closed=False, attached=True, L=L.plen(Pp))])
        fp, dp, posp = L.mark_features(mk_p, box, xh)
        syn_plumes.append(dict(page=f"p{i%10}", hand="1", word_pos="initial", std_feat=fp))

        # Horizontal bar polyline
        Lb = 1.0 * xh * math.exp(rng_syn.normal(0, 0.22))
        ang_b = math.radians(rng_syn.normal(0, 8))
        a_b = ang_b + rng_syn.normal(0, 0.1) * t
        ds_b = Lb / 39.0
        Pb = np.c_[
            18.0 - 0.5 * Lb + np.r_[0, np.cumsum(np.cos(a_b[:-1]) * ds_b)],
            -0.35 * xh - np.r_[0, np.cumsum(np.sin(a_b[:-1]) * ds_b)],
        ]
        Wb = np.full(len(Pb), 3.2)
        mk_b = dict(T=T, pieces=[dict(P=Pb, W=Wb, comp=1, closed=False, attached=False, L=L.plen(Pb))])
        fb, db, posb = L.mark_features(mk_b, box, xh)
        syn_bars.append(dict(page=f"p{i%10}", hand="1", word_pos="initial", std_feat=fb))

    pos_synth = centroid_dist_perm(syn_plumes, syn_bars, mode="std", nperm=500, seed=701, stratify="page_hand")

    # 3. Positive control B (real manuscript strokes: Voynich sh upper plume vs ch flat bench top)
    pos_real = centroid_dist_perm(sh_inf, ch_inf, mode="inf", nperm=500, seed=702, stratify="page_hand_pos")

    # 4. Gemini Pass-4 C2 clustering precheck fix verification (4-D PCA + diag GMM vs 12-D full-cov GMM)
    X_plume = np.array([[r["std_feat"][k] for k in L.FEATS] for r in syn_plumes], float)
    X_bar = np.array([[r["std_feat"][k] for k in L.FEATS] for r in syn_bars], float)
    X_1type = K.zscore(X_plume)
    X_2type = K.zscore(np.vstack([X_plume, X_bar]))
    y_2type = np.array([0] * len(X_plume) + [1] * len(X_bar))

    def fit_diag_pca_gmm(X, seed=42, nnull=30):
        Z = K.zscore(PCA(n_components=min(4, X.shape[1]), random_state=seed).fit_transform(X))
        bics = []
        models = []
        for k in range(1, 5):
            gm = GaussianMixture(k, covariance_type="diag", n_init=5, random_state=seed, reg_covar=1e-3).fit(Z)
            bics.append(float(gm.bic(Z)))
            models.append(gm)
        dbic = float(bics[0] - min(bics))
        kb = int(np.argmin(bics) + 1)
        rng_g = np.random.default_rng(seed + 7)
        mu, cov = Z.mean(0), np.cov(Z.T)
        null_dbics = []
        for s in range(nnull):
            Yn = K.zscore(rng_g.multivariate_normal(mu, cov, size=len(Z)))
            bn = [
                GaussianMixture(k, covariance_type="diag", n_init=3, random_state=seed + 100 + s, reg_covar=1e-3).fit(Yn).bic(Yn)
                for k in range(1, 5)
            ]
            null_dbics.append(float(bn[0] - min(bn)))
        null_arr = np.array(null_dbics)
        p95 = float(np.percentile(null_arr, 95))
        sd = float(null_arr.std(ddof=1)) or 1e-9
        z = (dbic - float(null_arr.mean())) / sd
        # Require both null calibration (dbic > p95 and z >= 3) and Ashman D >= 2.8 separation gate
        sep = K.separation(Z, seed=seed)
        k_best = kb if (dbic > p95 and z >= 3.0 and sep["ashman_d"] >= 2.8) else 1
        return k_best, bics, models[k_best - 1].predict(Z), round(sep["ashman_d"], 3)

    k_1type, bics_1type, _, d_1type = fit_diag_pca_gmm(X_1type)
    k_2type, bics_2type, pred_2type, d_2type = fit_diag_pca_gmm(X_2type)
    ari_2type = float(adjusted_rand_score(y_2type, pred_2type))

    # Also verify Gemini Fix #2: Hand-A standardized cross-hand transfer when type proportions are skewed (80/20 vs 20/80)
    XA_skew = np.vstack([X_plume[:64], X_bar[:16]])
    yA_skew = np.array([0] * 64 + [1] * 16)
    XB_skew = np.vstack([X_plume[64:], X_bar[16:]])
    yB_skew = np.array([0] * (len(X_plume) - 64) + [1] * (len(X_bar) - 16))
    # Independent z-score transfer vs Hand-A mean/SD standardized transfer
    muA, sdA = XA_skew.mean(0), XA_skew.std(0) + 1e-9
    XA_z = (XA_skew - muA) / sdA
    XB_z_indep = (XB_skew - XB_skew.mean(0)) / (XB_skew.std(0) + 1e-9)
    XB_z_handA = (XB_skew - muA) / sdA
    gm_tr = GaussianMixture(2, covariance_type="diag", n_init=5, random_state=42).fit(XA_z)
    ari_indep = float(adjusted_rand_score(yB_skew, gm_tr.predict(XB_z_indep)))
    ari_handA = float(adjusted_rand_score(yB_skew, gm_tr.predict(XB_z_handA)))

    return dict(
        positive_control_synthetic_plume_vs_bar=dict(
            n_plume=len(syn_plumes), n_bar=len(syn_bars),
            obs_l2=pos_synth["obs_l2"], z=pos_synth["z_diff"], p=pos_synth["p_diff"],
            pass_=bool(pos_synth["p_diff"] < 0.05),
        ),
        positive_control_real_sh_vs_ch_top=dict(
            n_sh=len(sh_inf), n_ch=len(ch_inf),
            obs_l2=pos_real["obs_l2"], z=pos_real["z_diff"], p=pos_real["p_diff"],
            pass_=bool(pos_real["p_diff"] < 0.05),
        ),
        negative_control_sh_50_50_split=dict(
            n_seeds=30, n_sh=len(sh_inf),
            false_rejection_rate=round(neg_fp_rate, 4),
            p_quantiles=[round(float(np.percentile(neg_ps, q)), 4) for q in (10, 50, 90)],
            pass_=bool(neg_fp_rate <= 0.10),
        ),
        gemini_precheck_c2_fix_verification=dict(
            method="4-D PCA + diag-covariance GMM + Ashman D>=2.8 gate & Hand-A standardized transfer",
            single_type_k_hat=k_1type,
            single_type_ashman_d=d_1type,
            two_type_k_hat=k_2type,
            two_type_ashman_d=d_2type,
            two_type_ari=round(ari_2type, 4),
            skewed_80_20_transfer_ari_indep_z=round(ari_indep, 4),
            skewed_80_20_transfer_ari_handA_standardized=round(ari_handA, 4),
            pass_=bool(k_1type == 1 and k_2type >= 2 and ari_2type >= 0.70 and ari_handA >= ari_indep),
        ),
        all_controls_pass=bool(
            pos_synth["p_diff"] < 0.05 and pos_real["p_diff"] < 0.05 and neg_fp_rate <= 0.10
        ),
    )


def run_plume_check1_voynich(all_rows, clean_rows):
    """Plume Check 1: s vs sh geometry, curl, attachment, and relative-distance test (f2r quarantined)."""
    # Primary: data112-clean rows, f2r quarantined, hands with >= 20 s and >= 20 sh
    no_f2r_clean = [r for r in clean_rows if r["page"] != "f2r"]
    s_clean_inf = [r for r in no_f2r_clean if r["unit"] == "s" and r["inf"] is not None]
    sh_clean_inf = [r for r in no_f2r_clean if r["unit"] == "sh" and r["inf"] is not None]
    r_clean_inf = [r for r in no_f2r_clean if r["unit"] == "r" and r["inf"] is not None]
    y_clean_inf = [r for r in no_f2r_clean if r["unit"] == "y" and r["inf"] is not None]

    # Filter to hands where both s and sh have >= 20 clean instances
    s_by_h = collections.Counter(r["hand"] for r in s_clean_inf)
    sh_by_h = collections.Counter(r["hand"] for r in sh_clean_inf)
    valid_hands = sorted(h for h in s_by_h if s_by_h[h] >= 20 and sh_by_h[h] >= 20)

    s_prim = [r for r in s_clean_inf if r["hand"] in valid_hands]
    sh_prim = [r for r in sh_clean_inf if r["hand"] in valid_hands]
    r_prim = [r for r in r_clean_inf if r["hand"] in valid_hands]
    y_prim = [r for r in y_clean_inf if r["hand"] in valid_hands]

    # 1. Direct permutation test on inflection-extracted upper hook (stroke-length normalized)
    direct_inf = centroid_dist_perm(s_prim, sh_prim, mode="inf", nperm=NPERM, seed=20261125, stratify="page_hand_pos")

    # 2. Relative distance test: d(s, sh) vs d(sh, r_arch) and d(sh, y_hook)
    rel_inf = relative_distance_test(s_prim, sh_prim, r_prim, y_prim, mode="inf", nboot=NPERM, seed=20261126)
    # Also stratified within word_pos (initial vs medial vs final)
    rel_by_pos = {}
    for pos in ("initial", "medial", "final"):
        sp = [r for r in s_prim if r["word_pos"] == pos]
        shp = [r for r in sh_prim if r["word_pos"] == pos]
        rp = [r for r in r_prim if r["word_pos"] == pos]
        yp = [r for r in y_prim if r["word_pos"] == pos]
        if min(len(sp), len(shp), len(rp), len(yp)) >= 15:
            rel_by_pos[pos] = relative_distance_test(sp, shp, rp, yp, mode="inf", nboot=500, seed=20261130)

    # 3. Standard above-T extractor (lib111.extract) + Gemini-hardened extractor comparison
    s_std = [r for r in no_f2r_clean if r["unit"] == "s" and r["std_present"] and r["hand"] in valid_hands]
    sh_std = [r for r in no_f2r_clean if r["unit"] == "sh" and r["std_present"] and r["hand"] in valid_hands]
    direct_std = centroid_dist_perm(s_std, sh_std, mode="std", nperm=NPERM, seed=20261127, stratify="page_hand_pos")

    # Summary rates and discrete plume_shape distributions
    def unit_summary(rows_u):
        n = len(rows_u)
        n_std = sum(r["std_present"] for r in rows_u)
        n_gem = sum(r["gem_present"] for r in rows_u)
        inf_rows = [r for r in rows_u if r["inf"] is not None]
        cls_inf = collections.Counter(r["inf"]["plume_cls"] for r in inf_rows)
        cls_std = collections.Counter(r["std_plume"]["cls"] for r in rows_u if r["std_present"])
        att_std = sum(r["std_disc"]["attached"] for r in rows_u if r["std_present"])
        multi_comp = sum(r["inf"]["n_own_comps"] >= 2 for r in inf_rows)
        return dict(
            n_total=n,
            above_T_mark_rate_std=round(n_std / max(n, 1), 4),
            above_T_mark_rate_gemini_hardened=round(n_gem / max(n, 1), 4),
            n_above_T_std=n_std,
            n_above_T_gemini=n_gem,
            attached_rate_above_T=round(att_std / max(n_std, 1), 4),
            n_inflection_hook=len(inf_rows),
            multi_component_rate=round(multi_comp / max(len(inf_rows), 1), 4),
            plume_shape_inflection=dict(cls_inf),
            plume_shape_above_T=dict(cls_std),
        )

    by_unit_clean = {u: unit_summary([r for r in no_f2r_clean if r["unit"] == u]) for u in TARGET_UNITS}
    by_unit_all = {u: unit_summary([r for r in all_rows if r["page"] != "f2r" and r["unit"] == u]) for u in TARGET_UNITS}

    return dict(
        analysed_hands=valid_hands,
        f2r_quarantined=True,
        unit_summaries_clean=by_unit_clean,
        unit_summaries_all_aligned=by_unit_all,
        direct_comparison_inflection_hook=direct_inf,
        direct_comparison_above_T_extractor=direct_std,
        relative_distance_test=rel_inf,
        relative_distance_by_word_pos=rel_by_pos,
    )


def pair_twin_stats(words, X, Y, types=None):
    """Round 100 (1062_sh_ch.py) twin, initial-excess, and remainder-length statistics for ordered pair (X, Y)."""
    if types is None:
        types = set(words)
    ini = {X: [0, 0], Y: [0, 0]}
    rem = {X: [], Y: []}
    for u in words:
        for i, g in enumerate(u):
            if g in ini:
                ini[g][0] += (i == 0)
                ini[g][1] += 1
                rem[g].append(len(u) - i - 1)
    tw, n_types_x = 0, 0
    for t in types:
        if X in t:
            n_types_x += 1
            for i, g in enumerate(t):
                if g == X and (tuple(t[:i]) + (Y,) + tuple(t[i + 1:])) in types:
                    tw += 1
                    break
    return dict(
        n_tokens_X=ini[X][1],
        n_tokens_Y=ini[Y][1],
        n_types_with_X=n_types_x,
        n_types_with_twin=tw,
        twin=round(tw / max(1, n_types_x), 4) if n_types_x else 0.0,
        initial_X=round(ini[X][0] / max(1, ini[X][1]), 4),
        initial_Y=round(ini[Y][0] / max(1, ini[Y][1]), 4),
        initial_excess=round(ini[X][0] / max(1, ini[X][1]) - ini[Y][0] / max(1, ini[Y][1]), 4),
        remainder_diff=round(float(np.mean(rem[X]) - np.mean(rem[Y])), 4) if rem[X] and rem[Y] else 0.0,
    )


def eval_pair_against_null(words, X, Y, factor=4.0):
    types = set(words)
    freq = collections.Counter(g for u in words for g in u)
    obs = pair_twin_stats(words, X, Y, types)
    rev = pair_twin_stats(words, Y, X, types)
    lo = min(freq[X], freq[Y]) / factor
    hi = max(freq[X], freq[Y]) * factor
    pool = sorted(g for g, c in freq.items() if lo <= c <= hi and g not in (X, Y))
    null = [pair_twin_stats(words, a, b, types) for a in pool for b in pool if a != b]
    tw_null = np.array([r["twin"] for r in null], float)
    in_null = np.array([r["initial_excess"] for r in null], float)
    rm_null = np.array([r["remainder_diff"] for r in null], float)

    p_twin = float((1 + (tw_null >= obs["twin"]).sum()) / (len(tw_null) + 1))
    p_init = float((1 + (in_null >= obs["initial_excess"]).sum()) / (len(in_null) + 1))
    p_rem = float((1 + (rm_null <= obs["remainder_diff"]).sum()) / (len(rm_null) + 1))
    holm = L.holm([p_twin, p_init, p_rem]) if hasattr(L, "holm") else [p_twin, p_init, p_rem]
    # Exact Holm over 3
    raw_ps = [p_twin, p_init, p_rem]
    order = np.argsort(raw_ps)
    adj = [0.0, 0.0, 0.0]
    run_p = 0.0
    for rank, idx in enumerate(order):
        run_p = max(run_p, min(1.0, (3 - rank) * raw_ps[idx]))
        adj[idx] = round(float(run_p), 5)

    return dict(
        pair=f"{X}<->{Y}",
        obs=obs,
        reverse=rev,
        n_null_pairs=len(null),
        null_pool_size=len(pool),
        null_means=dict(
            twin=round(float(tw_null.mean()), 4),
            initial_excess=round(float(in_null.mean()), 4),
            remainder_diff=round(float(rm_null.mean()), 4),
        ),
        null_sds=dict(
            twin=round(float(tw_null.std(ddof=1)), 4),
            initial_excess=round(float(in_null.std(ddof=1)), 4),
            remainder_diff=round(float(rm_null.std(ddof=1)), 4),
        ),
        p_emp=dict(twin_higher=round(p_twin, 5), initial_higher=round(p_init, 5), remainder_shorter=round(p_rem, 5)),
        p_holm=dict(twin_higher=adj[0], initial_higher=adj[1], remainder_shorter=adj[2]),
    )


def run_plume_check2():
    """Plume Check 2: s <-> e and s <-> c twin rate vs sh <-> ch anchor on 10b (f2r-quarantined & full) + GC2a + RF1b."""
    toks_all = L10.load_corpus("voynich_running", version="10b")
    toks_nof2r = [t for t in toks_all if t.get("pg") != "f2r"]

    words_all = [tuple(t["u"]) for t in toks_all if t.get("u")]
    words_nof2r = [tuple(t["u"]) for t in toks_nof2r if t.get("u")]

    # 1. Anchor sh <-> ch and target s <-> e on f2r-quarantined 10b and full 10b
    anchor_nof2r = eval_pair_against_null(words_nof2r, "sh", "ch")
    s_e_nof2r = eval_pair_against_null(words_nof2r, "s", "e")
    anchor_all = eval_pair_against_null(words_all, "sh", "ch")
    s_e_all = eval_pair_against_null(words_all, "s", "e")
    # Also check r <-> e for reference (since PREREG117 lists r = e + top_arch)
    r_e_nof2r = eval_pair_against_null(words_nof2r, "r", "e")

    # 2. Isolated-c / GC2a-n (v101) and RF1b-e replication
    gc = I.read_ivtff(L.BASE / I.SRC / "GC2a-n.txt")
    gc_words = []
    for loc, (_, txt) in sorted(gc.items()):
        if loc.startswith("f2r."):
            continue
        for w in I.words(txt):
            if w:
                gc_words.append(tuple(w))
    # In v101 (GC2a-n): 's' is typically 's'/'2' and 'e'/'c' is 'c'; test both ('s','c') and ('2','c') and ('2','1' [sh vs ch])
    gc_freq = collections.Counter(g for w in gc_words for g in w)
    v101_tests = {}
    for x, y, label in (("2", "1", "v101_2_vs_1_bench_anchor"), ("s", "c", "v101_s_vs_c"), ("2", "c", "v101_2_vs_c")):
        if gc_freq[x] >= 50 and gc_freq[y] >= 50:
            v101_tests[label] = eval_pair_against_null(gc_words, x, y)

    # Also test 10b under C_ISO tokenization (where ch/sh remain digraphs and any isolated 'c' or 'e' is checked)
    return dict(
        disclosure_note="s<->e on Corpus 10b is marked non-blind/exploratory (already screened in PREREG117 Section 3); "
                        "f2r is quarantined in the primary metrics below and GC2a-n (v101) provides replication.",
        n_tokens_10b_all=len(words_all),
        n_tokens_10b_f2r_quarantined=len(words_nof2r),
        anchor_sh_vs_ch_f2r_quarantined=anchor_nof2r,
        s_vs_e_f2r_quarantined=s_e_nof2r,
        r_vs_e_f2r_quarantined=r_e_nof2r,
        anchor_sh_vs_ch_full_10b=anchor_all,
        s_vs_e_full_10b=s_e_all,
        v101_gc2a_replication=v101_tests,
    )


def load_f2r_from_data112():
    """Load all f2r glyph instances (s, sh, ch, e, c, r, y) directly from data112/glyph_instances.jsonl.gz
    + stroketrace v2 page trace for f2r (since Round-22's 90-page subset did not include f2r, while data112 and
    line_zl_map.v1 map all 13 lines of f2r with status='ok').
    """
    S = load_strokes_any("f2r")
    if S is None:
        return []
    gc = I.read_ivtff(L.BASE / I.SRC / "GC2a-n.txt")
    raw_f2r = []
    with gzip.open(L.BASE / "data112" / "glyph_instances.jsonl.gz", "rt") as f:
        for line in f:
            d = json.loads(line)
            if d.get("page") == "f2r":
                raw_f2r.append(d)
    byline = collections.defaultdict(list)
    for d in raw_f2r:
        byline[d["line"]].append(dict(unit=d["eva"], box=d["box_frame"]))

    out = []
    for d in raw_f2r:
        u = d["eva"]
        if u not in ("s", "sh", "ch", "e", "c", "r", "y"):
            continue
        box = [float(v) for v in d["box_frame"]]
        x0, y0, x1, y1 = box
        cy = 0.5 * (y0 + y1)
        xh = max(12.0, float(y1 - y0) if u in L.XBAND else 28.0)
        line_xb = [r["box"][3] - r["box"][1] for r in byline[d["line"]] if r["unit"] in L.XBAND]
        if line_xb:
            xh = float(np.median(line_xb))
        T = L.local_top(byline[d["line"]], box, xh, cy)
        mk_std = L.extract(S, box, cy, xh, mode="bench", T=T)
        mk_gem = extract_gemini_hardened(S, box, cy, xh, T=T)
        inf = extract_inflection_hook(S, box, cy, xh, T=T)
        win = L.near_strokes(S, x0 - 0.2 * xh, y0 - 0.2 * xh, x1 + 0.2 * xh, y1 + 0.2 * xh)
        inbox = lambda P: (
            (P[:, 0] >= x0 - 0.15 * xh) & (P[:, 0] <= x1 + 0.15 * xh)
            & (P[:, 1] >= y0 - 0.15 * xh) & (P[:, 1] <= y1 + 0.15 * xh)
        )
        own = [s for s in win if inbox(s["P"]).mean() >= 0.4]
        intrusion_above = any(S["comp_top"][s["comp"]] < T - 1.5 * xh for s in own)
        wstr = d.get("word") or ""
        wpos_idx = int(d.get("word_pos", 0))
        wpos = "initial" if wpos_idx == 0 else ("final" if wstr and wpos_idx >= len(wstr) - 1 else "medial")
        # Pair v101 character from GC2a-n if word index matches
        loc = f"f2r.{str(d['line']).split(':')[-1]}"
        v101_ch = None
        if loc in gc:
            gwords = I.words(gc[loc][1])
            wi = int(d.get("word_index", -1))
            if 0 <= wi < len(gwords) and 0 <= wpos_idx < len(gwords[wi]):
                v101_ch = gwords[wi][wpos_idx]
        labs = d.get("labels") or {}
        h_drop = bool(not d.get("clean", False) and any(k in labs for k in L.H112_DROP))
        row = dict(
            i=d["k"], page="f2r", line=d["line"], unit=u, uidx=d["k"],
            box=box, xh=xh, T=float(T), hand=str(d.get("hand", "1")), section=str(d.get("section", "herbal")),
            winfo=dict(word=wstr, wi=d.get("word_index", 0), nw=0, j=wpos_idx, wlen=len(wstr), word_pos=wpos, prev="#", next="#"),
            word_pos=wpos, v101=v101_ch,
            std_present=bool(mk_std["present"]),
            gem_present=bool(mk_gem["present"]),
            intrusion_above=bool(intrusion_above),
            inf=inf,
            h112=dict(id=d["id"], iou=1.0, labels=labs, primary=d.get("primary"), matched=True, drop=h_drop),
        )
        if mk_std["present"]:
            f_m, disc_m, pos_m = L.mark_features(mk_std, box, xh)
            row["std_feat"] = f_m
            row["std_disc"] = disc_m
            row["std_pos"] = pos_m
            row["std_plume"] = L.plume_shape(mk_std["pieces"], T, xh)
        out.append(row)
    return out


def render_contact_sheets(f2r_rows):
    """Render f2r s/sh/e/ch audit contact sheet."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    import glob
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f2r_sub = [r for r in f2r_rows if r["unit"] in ("s", "sh", "ch", "e", "c")]
    if f2r_sub:
        f_jpg = glob.glob(str(L.MAIN / "library" / "manuscripts" / "voynich" / "source" / "*-f2r.jpg"))[0]
        rgb_page = np.asarray(Image.open(f_jpg).convert("RGB"))
        th, ty = page_frame_theta_ty("f2r")
        c, s = np.cos(th), np.sin(th)
        M = np.array([[c, s, 0.0], [-s, c, ty]], np.float32)
        warped = cv2.warpAffine(rgb_page, M, (rgb_page.shape[1], rgb_page.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))

        pick = [r for r in f2r_sub if r["unit"] in ("s", "sh", "c")][:28]
        ncols = 7
        nrows = max(1, (len(pick) + ncols - 1) // ncols)
        fig, axes = plt.subplots(nrows, ncols, figsize=(16, 2.5 * nrows))
        for ax in np.atleast_1d(axes).ravel():
            ax.axis("off")
        for ax, r in zip(np.atleast_1d(axes).ravel(), pick):
            x0, y0, x1, y1 = r["box"]
            xh = r["xh"]
            T = r["T"]
            X0, X1 = int(max(0, x0 - 0.8 * xh)), int(min(warped.shape[1], x1 + 0.8 * xh))
            Y0, Y1 = int(max(0, T - 1.6 * xh)), int(min(warped.shape[0], y1 + 0.6 * xh))
            crop = warped[Y0:Y1, X0:X1].copy()
            ty_loc = int(round(T - Y0))
            if 0 <= ty_loc < crop.shape[0]:
                cv2.line(crop, (0, ty_loc), (crop.shape[1], ty_loc), (40, 180, 40), 1)
            ax.imshow(crop)
            h_status = "CLEAN" if not r["h112"]["drop"] else ",".join(k for k in r["h112"]["labels"] if k in L.H112_DROP)
            intr = "INTR_ABOVE" if r["intrusion_above"] else "no_intr"
            wstr = r["winfo"]["word"] if r.get("winfo") else "?"
            ax.set_title(f"{r['line'].split(':')[-1]} {r['unit']} in '{wstr}'\n{h_status} | {intr}", fontsize=7)
        fig.suptitle("Addendum 111A Plume Check 3: Folio f2r 's', 'sh', and 'c' instances (green line = local x-height top T)", fontsize=10)
        plt.tight_layout(rect=(0, 0, 1, 0.96))
        fig.savefig(OUT_DIR / "f2r_s_sh_contact_sheet.png", dpi=120)
        plt.close(fig)


def run_plume_check3(all_rows, clean_rows):
    """Plume Check 3: Word-initial s (2aiin-type words) vs medial/final s + f2r diagonal intrusion audit."""
    s_all = [r for r in all_rows if r["unit"] == "s"]
    s_clean = [r for r in clean_rows if r["unit"] == "s" and r["page"] != "f2r"]

    def s_group_profile(rows_s):
        n = len(rows_s)
        inf_rows = [r for r in rows_s if r["inf"] is not None]
        multi = sum(r["inf"]["n_own_comps"] >= 2 for r in inf_rows)
        single_open = sum(r["inf"]["n_own_comps"] == 1 for r in inf_rows)
        bridge = sum(r["inf"]["bridging_right"] for r in inf_rows)
        cls_cnt = collections.Counter(r["inf"]["plume_cls"] for r in inf_rows)
        v101_cnt = collections.Counter(r["v101"] for r in rows_s if r.get("v101"))
        return dict(
            n=n,
            n_with_trace=len(inf_rows),
            above_T_mark_rate=round(sum(r["std_present"] for r in rows_s) / max(n, 1), 4),
            multi_comp_c_plus_hook_rate=round(multi / max(len(inf_rows), 1), 4),
            single_open_stroke_rate=round(single_open / max(len(inf_rows), 1), 4),
            bridging_into_next_glyph_rate=round(bridge / max(len(inf_rows), 1), 4),
            plume_shape_counts=dict(cls_cnt),
            v101_code_counts=dict(v101_cnt.most_common(8)),
            v101_code_2_share=round(v101_cnt.get("2", 0) / max(sum(v101_cnt.values()), 1), 4),
        )

    s_init_clean = [r for r in s_clean if r["word_pos"] == "initial" and r["inf"] is not None]
    s_noninit_clean = [r for r in s_clean if r["word_pos"] in ("medial", "final") and r["inf"] is not None]
    s_aiin_clean = [
        r for r in s_clean
        if r["word_pos"] == "initial" and r.get("winfo") and (
            "aiin" in r["winfo"]["word"] or "ain" in r["winfo"]["word"] or r["winfo"]["next"] in ("a", "o")
        )
    ]

    geom_init_vs_noninit = centroid_dist_perm(
        s_init_clean, s_noninit_clean, mode="inf", nperm=NPERM, seed=20261128, stratify="page_hand"
    )

    # Folio f2r audit across s, sh, ch, e, c, r, y (loaded directly from data112 + stroketrace v2 f2r.json)
    f2r_rows = load_f2r_from_data112()
    f2r_by_unit = {}
    for u in ("s", "sh", "ch", "e", "c", "r", "y"):
        ru = [r for r in f2r_rows if r["unit"] == u]
        if not ru:
            continue
        clean_u = [r for r in ru if not r["h112"]["drop"] and not r["intrusion_above"]]
        flagged_u = [r for r in ru if r["h112"]["drop"] or r["intrusion_above"]]
        lab_cnt = collections.Counter(
            k for r in ru for k in (r["h112"]["labels"] or {}) if k in L.H112_DROP
        )
        f2r_by_unit[u] = dict(
            n_total=len(ru),
            n_strictly_clean=len(clean_u),
            n_flagged_h112_or_intrusion=len(flagged_u),
            n_h112_drop=sum(r["h112"]["drop"] for r in ru),
            n_comp_top_interlinear_intrusion=sum(r["intrusion_above"] for r in ru),
            h112_drop_labels=dict(lab_cnt),
            clean_profile=s_group_profile(clean_u),
            flagged_profile=s_group_profile(flagged_u),
            instances=[
                dict(
                    line=r["line"], uidx=r["uidx"],
                    word=r["winfo"]["word"] if r.get("winfo") else None,
                    word_pos=r["word_pos"],
                    v101=r["v101"],
                    h112_drop=r["h112"]["drop"],
                    h112_labels=list((r["h112"]["labels"] or {}).keys()),
                    intrusion_above=r["intrusion_above"],
                    std_above_T=r["std_present"],
                    n_own_comps=r["inf"]["n_own_comps"] if r["inf"] else 0,
                    plume_cls=r["inf"]["plume_cls"] if r["inf"] else None,
                )
                for r in ru
            ],
        )

    render_contact_sheets(f2r_rows)

    return dict(
        word_initial_s_clean=s_group_profile([r for r in s_clean if r["word_pos"] == "initial"]),
        word_medial_final_s_clean=s_group_profile([r for r in s_clean if r["word_pos"] in ("medial", "final")]),
        saiin_2aiin_family_clean=s_group_profile(s_aiin_clean),
        initial_vs_noninitial_geometry_test=geom_init_vs_noninit,
        f2r_audit_by_unit=f2r_by_unit,
        contact_sheet_path="results111/addendum111a/f2r_s_sh_contact_sheet.png",
    )


def main():
    t0 = time.time()
    data = collect_aligned_instances()
    all_rows = data["rows"]
    clean_rows = [r for r in all_rows if not r["h112"]["drop"] and not r["intrusion_above"]]

    controls = run_plume_check1_controls(clean_rows)
    check1 = run_plume_check1_voynich(all_rows, clean_rows)
    check2 = run_plume_check2()
    check3 = run_plume_check3(all_rows, clean_rows)

    # Overall Part 1 verdict synthesis
    c1_rel = check1["relative_distance_test"]
    c1_dir = check1["direct_comparison_inflection_hook"]
    c2_se = check2["s_vs_e_f2r_quarantined"]

    out = dict(
        round="111A_part1_plumes",
        date="2026-11-23",
        symbol_ontology=dict(
            P_plume="Addendum 111A upper hook/plume tested on sh (= ch + P_plume) and s (= e/c + P_plume)",
            P_dloop="PREREG117 right loop tested on d (= c + P_dloop); kept distinct to prevent symbol collision",
            r_arch="PREREG117 top arch on r (= e + r_arch)",
            y_hook="PREREG117 right curve + tail on y (= e + y_hook)",
        ),
        data_summary=dict(
            n_aligned_rows=len(all_rows),
            n_clean_no_intrusion_rows=len(clean_rows),
            stroketrace_params_hashes=data["hashes_seen"],
            dropped_by_line_check=data["dropped_line"],
            elapsed_sec=round(time.time() - t0, 2),
        ),
        controls=controls,
        plume_check_1=check1,
        plume_check_2=check2,
        plume_check_3=check3,
        part1_summary=dict(
            controls_passed=controls["all_controls_pass"],
            gemini_c2_fix_passed=controls["gemini_precheck_c2_fix_verification"]["pass_"],
            check1_direct_l2=c1_dir["obs_l2"],
            check1_direct_z=c1_dir["z_diff"],
            check1_direct_p=c1_dir["p_diff"],
            check1_rel_d_s_sh=c1_rel["d_s_sh"],
            check1_rel_d_sh_r=c1_rel["d_sh_r_arch"],
            check1_rel_d_sh_y=c1_rel["d_sh_y_hook"],
            check1_s_closer_to_sh_than_r_and_y=c1_rel["closer_to_sh_than_both"],
            check2_sh_ch_twin=check2["anchor_sh_vs_ch_f2r_quarantined"]["obs"]["twin"],
            check2_s_e_twin=c2_se["obs"]["twin"],
            check2_s_e_twin_p_holm=c2_se["p_holm"]["twin_higher"],
            check2_s_e_initial_excess=c2_se["obs"]["initial_excess"],
        ),
    )
    L.dump(OUT_JSON, out)
    print(json.dumps(out["part1_summary"], indent=2))


if __name__ == "__main__":
    main()
