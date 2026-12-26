#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Proposal AE-6 clustering arm. Design locked in
PREREG_AE6_CLUSTERING.md before this script was run. Same representation
and controls as AE / AE-2; k-selection is the sequential subsample stability selection (no BIC anywhere):
S(k) = median pairwise ARI of B=20 80%-subsample GMM fits on pairwise
intersections; tau_stab = q95 of the per-seed max S over 30 single-class
seeds at matched n; k = largest consecutive k from 2 with S(k) >= tau.

Stages:
  controls  synthetic Gothic textura controls (power / FPR gates)
  voynich   size-matched subsample selection over the 1,395 primary p/f
            instances; refuses to run unless controls_ae6.json passes
  meta      contingency tests of the frozen assignments vs metadata
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import collections
import gzip
import json
import pathlib
import subprocess
import sys
import time

import numpy as np
import cv2
from PIL import Image

MS = code_root()
MAIN = main_root()
sys.path.insert(0, str(MS / "scripts130"))
import common130 as C130  # noqa: E402

from sklearn.decomposition import PCA  # noqa: E402
from sklearn.metrics import adjusted_rand_score  # noqa: E402
from sklearn.mixture import GaussianMixture  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

SEED = 172700
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "results_ae6"
TEXTURA_SVG = MS / "data45" / "gothic_textura_fonts" / "svg"
LETTER_FILE = {"a": "unifrakturmaguntia.u0061.svg", "o": "unifrakturmaguntia.u006F.svg",
               "m": "unifrakturmaguntia.u006D.svg", "u": "unifrakturmaguntia.u0075.svg",
               "n": "unifrakturmaguntia.u006E.svg"}


# ---------------------------------------------------------------- features
def features_from_rep(rep):
    ori = rep["ori_unit"]  # (4, 64, 64), L2-normalised orientation field
    o = ori.reshape(4, 16, 4, 16, 4).mean(axis=(2, 4))
    can = rep["can"].astype(np.float32).reshape(16, 4, 16, 4).mean(axis=(1, 3))
    return np.concatenate([o.ravel(), can.ravel()]).astype(np.float32)


def embed(X, seed):
    Xs = StandardScaler().fit_transform(X)
    n_comp = int(min(30, Xs.shape[0] - 1, Xs.shape[1]))
    return PCA(n_components=n_comp, random_state=seed).fit_transform(Xs)


def fit_gmm(Z, k, seed):
    return GaussianMixture(n_components=k, covariance_type="diag", n_init=2,
                           max_iter=300, reg_covar=1e-4,
                           random_state=seed).fit(Z)


def stability_S(Z, k, seed, B=20):
    """Median pairwise ARI of B 80%-subsample fits, computed on the
    pairwise intersections (ARI is label-permutation invariant)."""
    n = len(Z)
    m = max(k + 2, int(round(0.8 * n)))
    rng = np.random.default_rng(seed * 7919 + k)
    subs = []
    for b in range(B):
        idx = np.sort(rng.choice(n, size=m, replace=False))
        gm = fit_gmm(Z[idx], k, seed * 1000 + b)
        subs.append((idx, gm.predict(Z[idx])))
    aris = []
    for a in range(B):
        ia, la = subs[a]
        pos_a = {int(v): i for i, v in enumerate(ia)}
        for b in range(a + 1, B):
            ib, lb = subs[b]
            common = [int(v) for v in ib if int(v) in pos_a]
            if len(common) < 4:
                continue
            va = [la[pos_a[v]] for v in common]
            pos_b = {int(v): i for i, v in enumerate(ib)}
            vb = [lb[pos_b[v]] for v in common]
            aris.append(adjusted_rand_score(va, vb))
    return float(np.median(aris)) if aris else 0.0


def select_k(Z, seed, tau):
    """Consecutive-from-2 rule: k=1 if S(2) < tau; else the largest
    consecutive k from 2 with S(k) >= tau (stop at first failure)."""
    S = {k: stability_S(Z, k, seed) for k in range(2, 7)}
    chosen = 1
    for k in range(2, 7):
        if S[k] >= tau:
            chosen = k
        else:
            break
    return chosen, S


def tight(mask):
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return None
    return mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


# ---------------------------------------------------------------- controls
_base_cache = {}

def base_letter(letter):
    if letter in _base_cache:
        return _base_cache[letter]
    src = TEXTURA_SVG / LETTER_FILE[letter]
    with tempfile_png(src) as png:
        gray = np.array(Image.open(png).convert("L"))
    _base_cache[letter] = gray
    return gray


import contextlib
import tempfile

@contextlib.contextmanager
def tempfile_png(svg_path):
    fd, name = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    try:
        subprocess.run(["convert", "-background", "white", "-density", "300",
                        str(svg_path), name], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        yield name
    finally:
        os.unlink(name)


def jitter_instance(base_gray, rng):
    h, w = base_gray.shape
    scale = rng.uniform(0.85, 1.15)
    ang = rng.uniform(-2.5, 2.5)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale)
    M[0, 2] += rng.uniform(-4, 4)
    M[1, 2] += rng.uniform(-4, 4)
    img = cv2.warpAffine(base_gray, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=255)
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.5, 1.3))
    noise = rng.normal(0, rng.uniform(3, 9), img.shape)
    img = np.clip(img.astype(np.float32) + noise, 0, 255)
    mask = img < rng.uniform(100, 170)
    r = rng.random()
    k3 = np.ones((3, 3), np.uint8)
    if r < 0.25:
        mask = cv2.dilate(mask.astype(np.uint8), k3) > 0
    elif r < 0.5:
        mask = cv2.erode(mask.astype(np.uint8), k3) > 0
    return mask


def render_sample(letter_counts, seed):
    rng = np.random.default_rng(seed)
    masks, labels = [], []
    for li, (letter, n) in enumerate(letter_counts):
        base = base_letter(letter)
        for _ in range(n):
            m = tight(jitter_instance(base, rng))
            if m is None or m.sum() < 30:
                continue
            masks.append(m)
            labels.append(li)
    reps = [C130.make_rep(m) for m in masks]
    X = np.stack([features_from_rep(r) for r in reps])
    return embed(X, seed), labels


def control_trial(letter_counts, seed, tau=None):
    Z, labels = render_sample(letter_counts, seed)
    if tau is None:
        # calibration mode: report S(k) for every k
        S = {k: stability_S(Z, k, seed) for k in range(2, 7)}
        return {"n": len(labels), "S": {str(k): round(v, 4) for k, v in S.items()},
                "max_S": float(max(S.values()))}
    k, S = select_k(Z, seed, tau)
    ari = None
    if len(set(labels)) > 1:
        gm = fit_gmm(Z, k, seed)
        ari = float(adjusted_rand_score(labels, gm.predict(Z)))
    return {"k": k, "ari": ari, "n": len(labels),
            "S": {str(kk): round(v, 4) for kk, v in S.items()}}


def calibrate_theta(n, seeds):
    vals = []
    for sd in seeds:
        r = control_trial([("a", n)], sd)
        vals.append(r["max_S"])
    tau = float(np.percentile(vals, 95))
    print(f"tau_stab calibrated at n={n}: {tau:.4f} (q95 of per-seed max S over {len(seeds)} seeds)", flush=True)
    return tau, vals


def run_controls():
    OUT.mkdir(parents=True, exist_ok=True)
    cal80 = [SEED + 3000 + s for s in range(30)]
    cal120 = [SEED + 3500 + s for s in range(30)]
    cal240 = [SEED + 3800 + s for s in range(30)]
    theta80, cal80_vals = calibrate_theta(80, cal80)
    theta120, cal120_vals = calibrate_theta(120, cal120)
    theta240, cal240_vals = calibrate_theta(240, cal240)
    tasks = {
        "fpr_single_a": ([("a", 80)], theta80, SEED + 4000, lambda r: r["k"] >= 2),
        "power_2shape_a_o": ([("a", 40), ("o", 40)], theta80, SEED + 5000,
                             lambda r: r["k"] == 2 and r["ari"] >= 0.80),
        "power_3shape_a_o_m": ([("a", 40), ("o", 40), ("m", 40)], theta120, SEED + 6000,
                               lambda r: r["k"] == 3 and r["ari"] >= 0.80),
        "hard_pair_u_n_report_only": ([("u", 40), ("n", 40)], theta80, SEED + 7000,
                                      lambda r: r["k"] == 2 and r["ari"] >= 0.80),
    }
    results = {}
    for name, (counts, theta, base_seed, hit) in tasks.items():
        t0 = time.time()
        trials = []
        for s in range(30):
            r = control_trial(counts, base_seed + s, theta)
            r["hit"] = bool(hit(r))
            trials.append(r)
        rate = float(np.mean([t["hit"] for t in trials]))
        results[name] = {"rate": rate, "trials": trials, "sec": round(time.time() - t0, 1)}
        print(name, "rate", rate, f"({results[name]['sec']}s)", flush=True)
    gates = {
        "power_2shape": results["power_2shape_a_o"]["rate"] >= 0.80,
        "power_3shape": results["power_3shape_a_o_m"]["rate"] >= 0.80,
        "fpr": results["fpr_single_a"]["rate"] <= 0.05,
    }
    out = {"seed": SEED, "tau_stab_80": theta80, "tau_stab_120": theta120,
           "tau_stab_240": theta240,
           "cal80_max_S": cal80_vals, "cal120_max_S": cal120_vals,
           "cal240_max_S": cal240_vals,
           "gates": gates, "all_pass": all(gates.values()), "tasks": results}
    (OUT / "controls_ae6.json").write_text(json.dumps(out, indent=1))
    print("CONTROLS", gates, "ALL PASS" if out["all_pass"] else "FAILED")
    return out


# ---------------------------------------------------------------- voynich
def load_instances():
    path = MS / "data112" / "glyph_instances.jsonl.gz"
    insts = []
    with gzip.open(path, "rt") as f:
        for line in f:
            r = json.loads(line)
            if r.get("primary") and r.get("eva") in ("p", "f"):
                insts.append(r)
    return insts


def page_images():
    src = MAIN / "library" / "manuscripts" / "voynich" / "source"
    m = {}
    for p in src.glob("*.jpg"):
        if "-f" in p.name:
            m["f" + p.name.split("-f", 1)[1].replace(".jpg", "")] = p
    return m


_page_cache = {}

def page_gray(pages, page):
    if page not in _page_cache:
        if page not in pages:
            return None
        _page_cache.clear()
        _page_cache[page] = np.array(Image.open(pages[page]).convert("L"))
    return _page_cache[page]


def mask_from_box(gray, box):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(gray.shape[1], x1), min(gray.shape[0], y1)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None, "degenerate box"
    crop = gray[y0:y1, x0:x1]
    _, bw = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    mask = bw < 128
    # drop speck components < 8 px
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = np.zeros_like(mask)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= 8:
            keep[lab == i] = True
    mask = keep
    ink = int(mask.sum())
    if ink < 30:
        return None, f"ink {ink} < 30"
    if ink / mask.size > 0.65:
        return None, f"ink fraction {ink / mask.size:.2f} > 0.65"
    return tight(mask), "ok"


def validation_overlap(insts):
    """Median D_reg between clean_patch reps (aligned records) and JPG/Otsu
    reps for box-matched instances; a mask-quality check on the cheap route."""
    ph, m951 = C130._load_helper_modules()
    K, E = m951.K, m951.E
    recs, _, _, _ = K.C.aligned_records_with_index()
    pages = page_images()
    by_page = collections.defaultdict(list)
    for it in insts:
        by_page[it["id"].split(".")[0]].append(it)
    dists, used = [], 0
    for r in recs:
        if r.get("unit") not in ("p", "f"):
            continue
        cands = by_page.get(r["page"], [])
        if not cands:
            continue
        rc = ((r["box"][0] + r["box"][2]) / 2, (r["box"][1] + r["box"][3]) / 2)
        best, bd = None, 1e18
        for it in cands:
            b = it["box_page"]
            d = ((b[0] + b[2]) / 2 - rc[0]) ** 2 + ((b[1] + b[3]) / 2 - rc[1]) ** 2
            if d < bd:
                bd, best = d, it
        if best is None or bd > 60 ** 2:
            continue
        try:
            c, fl = K.crop_any(r)
            if c is None or c.max() <= 0:
                continue
            m_clean = E.clean_patch(c, xh_canvas=K.XH) > 0.5
        except Exception:
            continue
        gray = page_gray(pages, r["page"])
        if gray is None:
            continue
        m_jpg, why = mask_from_box(gray, best["box_page"])
        if m_jpg is None:
            continue
        d = C130.d_reg_pair(C130.make_rep(m_clean), C130.make_rep(m_jpg))
        dists.append(float(d))
        used += 1
    return {"n_overlap": used,
            "median_d_reg_clean_vs_jpg": float(np.median(dists)) if dists else None,
            "mean_d_reg_clean_vs_jpg": float(np.mean(dists)) if dists else None}


def run_voynich():
    controls = json.loads((OUT / "controls_ae6.json").read_text())
    if not controls["all_pass"]:
        print("REFUSING: controls did not all pass")
        return None
    theta240 = controls["tau_stab_240"]
    insts = load_instances()
    print("instances:", len(insts), flush=True)
    pages = page_images()
    reps, kept, failed = {}, [], collections.Counter()
    t0 = time.time()
    for it in insts:
        page = it["id"].split(".")[0]
        gray = page_gray(pages, page)
        if gray is None:
            failed["no page image"] += 1
            continue
        m, why = mask_from_box(gray, it["box_page"])
        if m is None:
            failed[why.split(" < ")[0].split(" > ")[0]] += 1
            continue
        reps[it["id"]] = C130.make_rep(m)
        kept.append(it)
    print(f"reps: {len(kept)} kept, failed: {dict(failed)} ({time.time() - t0:.0f}s)", flush=True)

    val = validation_overlap(insts)
    print("validation overlap:", val, flush=True)

    X = np.stack([features_from_rep(reps[it["id"]]) for it in kept])
    Z = embed(X, SEED)

    # size-matched selection: 30 subsamples of n=240, stability rule at tau_stab(240)
    rng = np.random.default_rng(SEED + 8000)
    sub_ks, sub_detail = [], []
    for s_i in range(30):
        idx = rng.choice(len(kept), size=240, replace=False)
        kk, S_s = select_k(Z[idx], SEED + 8000 + s_i, theta240)
        sub_ks.append(kk)
        sub_detail.append({"k": kk, "S": {str(a): round(b, 4) for a, b in S_s.items()}})
        print(f"subsample {s_i}: k={kk}", flush=True)
    counts = collections.Counter(sub_ks)
    top = max(counts.values())
    k = min(kk for kk, c in counts.items() if c == top)
    print("subsample k distribution:", dict(counts), "-> modal k:", k, flush=True)

    out = {"seed": SEED, "n_instances": len(insts), "n_clustered": len(kept),
           "failed": dict(failed), "validation_overlap": val,
           "tau_stab_240": theta240,
           "subsample_ks": sub_ks, "subsample_detail": sub_detail,
           "subsample_k_counts": {str(a): b for a, b in counts.items()},
           "chosen_k": k,
           "verdict": "STACKED_CLUSTER_VERIFIED" if k >= 2 else "CONTINUOUS_SPECTRUM"}
    if k == 1:
        (OUT / "eval_ae6.json").write_text(json.dumps(out, indent=1))
        print("VOYNICH DONE k = 1 CONTINUOUS_SPECTRUM")
        return out

    # one full-set fit at the modal k (fit only; no further selection)
    gm = GaussianMixture(n_components=k, covariance_type="diag", n_init=2,
                         max_iter=300, reg_covar=1e-4, random_state=SEED).fit(Z)
    labels = gm.predict(Z)
    out["full_fit_S"] = {str(k): round(stability_S(Z, k, SEED), 4) for k in range(2, 7)}

    # silhouettes for context (sampled)
    from sklearn.metrics import silhouette_score
    sil = {}
    rng_s = np.random.default_rng(SEED)
    idx_s = rng_s.choice(len(Z), size=min(800, len(Z)), replace=False)
    for kk in range(2, 7):
        gm2 = GaussianMixture(n_components=kk, covariance_type="diag", n_init=2,
                              max_iter=300, reg_covar=1e-4, random_state=SEED).fit(Z)
        sil[kk] = float(silhouette_score(Z[idx_s], gm2.predict(Z)[idx_s]))
    out["silhouette_sampled"] = {str(kk): round(v, 4) for kk, v in sil.items()}

    # medoids + overlays
    overlay_paths = []
    medoid_info = {}
    for c in range(k):
        members = [i for i in range(len(kept)) if labels[i] == c]
        rng_c = np.random.default_rng(SEED + c)
        sample = list(rng_c.choice(members, size=min(50, len(members)), replace=False))
        best, best_sum = None, 1e18
        for i in sample:
            sm = sum(C130.d_reg_pair(reps[kept[i]["id"]], reps[kept[j]["id"]])
                     for j in sample if j != i)
            if sm < best_sum:
                best_sum, best = sm, i
        medoid_info[str(c)] = {"size": len(members),
                               "medoid_instance": kept[best]["id"],
                               "medoid_mean_d_reg": float(best_sum / max(1, len(sample) - 1))}
        mean_can = np.mean([reps[kept[i]["id"]]["can"] for i in members], axis=0)
        med_can = reps[kept[best]["id"]]["can"]
        strip = np.concatenate([mean_can, np.ones((64, 4)), med_can], axis=1)
        img = Image.fromarray((255 - (strip * 255)).astype(np.uint8))
        pp = OUT / f"overlay_cluster_{c}.png"
        img.save(pp)
        overlay_paths.append(str(pp))
    imgs = [np.array(Image.open(pp)) for pp in overlay_paths]
    combo = np.concatenate([np.pad(im, ((0, 0), (0, 6)), constant_values=255) for im in imgs], axis=1)
    Image.fromarray(combo).save(OUT / "overlay_all_clusters.png")
    out["clusters"] = medoid_info
    out["overlays"] = overlay_paths

    assignments = [{"instance": kept[i]["id"], "cluster": int(labels[i]),
                    "eva": kept[i]["eva"], "hand": kept[i].get("hand"),
                    "word_pos": kept[i].get("word_pos"),
                    "word_index": kept[i].get("word_index"),
                    "section": kept[i].get("section")} for i in range(len(kept))]
    with open(OUT / "assignments_ae6.jsonl", "w") as f:
        for a in assignments:
            f.write(json.dumps(a) + "\n")
    (OUT / "eval_ae6.json").write_text(json.dumps(out, indent=1))
    print("VOYNICH DONE k =", k, out["verdict"])
    return out


# ---------------------------------------------------------------- metadata
def g_test(table):
    t = np.array(table, dtype=float)
    rs, cs = t.sum(1, keepdims=True), t.sum(0, keepdims=True)
    exp = rs @ cs / t.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where((t > 0) & (exp > 0), t * np.log(t / np.where(exp == 0, 1, exp)), 0.0)
    return float(2 * terms.sum())


def perm_p(table, seed, n_perm=10000):
    t = np.array(table)
    g0 = g_test(t)
    rows, cols = t.sum(1), t.sum(0)
    rng = np.random.default_rng(seed)
    flat_rows = np.repeat(np.arange(len(rows)), rows.astype(int))
    flat_cols = np.repeat(np.arange(len(cols)), cols.astype(int))
    hits = 0
    for _ in range(n_perm):
        pc = rng.permutation(flat_cols)
        tab = np.zeros_like(t)
        np.add.at(tab, (flat_rows, pc), 1)
        if g_test(tab) >= g0:
            hits += 1
    return g0, (hits + 1) / (n_perm + 1)


def run_meta():
    ev = json.loads((OUT / "eval_ae6.json").read_text())
    k = ev["chosen_k"]
    rows = [json.loads(l) for l in open(OUT / "assignments_ae6.jsonl")]
    # paragraph-first via corpora10b pi flag, keyed page.line.word_index
    corp = json.loads((MAIN / "data10" / "corpora10b.json").read_text())
    pi = {}
    toks = corp["tokens"] if isinstance(corp, dict) else corp
    for tok in toks:
        pi[tok["id"]] = bool(tok.get("pi"))
    hits = 0
    for r in rows:
        page, line_no, _ = r["instance"].split(".")
        key = f"{page}.{line_no}.{r['word_index']}"
        r["para_first"] = pi.get(key)
        hits += r["para_first"] is not None
    print(f"para_first join: {hits}/{len(rows)}")
    tests = {}
    defs = {
        "hand": lambda r: r["hand"],
        "word_initial": lambda r: (r["word_pos"] == 0) if r["word_pos"] is not None else None,
        "para_first": lambda r: r["para_first"],
        "letter": lambda r: r["eva"],
    }
    for name, fn in defs.items():
        cats = sorted({fn(r) for r in rows if fn(r) is not None}, key=str)
        if len(cats) < 2:
            tests[name] = {"skipped": "fewer than 2 categories"}
            continue
        tab = [[sum(1 for r in rows if r["cluster"] == c and fn(r) == cat)
                for cat in cats] for c in range(k)]
        g, p = perm_p(tab, SEED + 77)
        tests[name] = {"categories": [str(c) for c in cats], "table": tab, "G": round(g, 2), "p_perm": p}
    ps = sorted((v["p_perm"], n) for n, v in tests.items() if "p_perm" in v)
    m = len(ps)
    for rank, (p, n) in enumerate(ps):
        tests[n]["p_holm"] = float(min(1.0, p * (m - rank)))
    out = {"chosen_k": k, "tests": tests}
    (OUT / "meta_ae6.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(tests, indent=1))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["controls", "voynich", "meta"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"controls": run_controls, "voynich": run_voynich, "meta": run_meta}[a.stage]()
