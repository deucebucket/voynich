#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 124: Controls & power pilot for reading order around drawings (issue #372).

Preregistration: scripts124/PREREG124_SPLIT_LINE_ORDER.md
Runs ALL prose controls (row-wise & column-wise), Voynich-calibrated C11 power controls
(row-wise & column-wise at ~1.19x effect), and within-page segment-shuffled negative control
BEFORE computing any real Voynich coupling numbers.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import json
import math
import pathlib
import random
import sys
import time
import zlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts10", "scripts37", "scripts51", "scripts80", "scripts82", "scripts86"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

import common80 as C80  # noqa: E402
import common82 as C82  # noqa: E402
import common86 as C86  # noqa: E402
import sim37  # noqa: E402

RES = BASE / "results124"
RES.mkdir(exist_ok=True)


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


def holm_dict(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for rank, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - rank)))
        out[k] = run
    return out


def extract_split_layout():
    """Extract the exact Voynich once-split line skeleton & metadata (NO coupling computed)."""
    toks = L.load_corpus("voynich_running", version="10b")
    gaps, gstats = C86.gap_map(toks)
    lines = [ln for ln in C86.line_list(toks) if ln["lt"] == "paragraph"]

    by_pg = collections.OrderedDict()
    for ln in lines:
        by_pg.setdefault(ln["pg"], []).append(ln)

    pages_data = []
    for pg, lns in by_pg.items():
        # Identify once-split lines and consecutive once-split pairs (contiguous runs)
        split_entries = []
        idx_map = {}  # line index in page -> position in split_entries
        for i, ln in enumerate(lns):
            g = gaps.get(ln["ln"], set())
            if len(g) == 1:
                k = next(iter(g))
                L_words = list(ln["words"][:k])
                R_words = list(ln["words"][k:])
                idx_map[i] = len(split_entries)
                split_entries.append({
                    "ln": ln["ln"],
                    "pg": pg,
                    "par": ln["par"],
                    "cell": ln["cell"],
                    "line_idx_in_pg": i,
                    "L": L_words,
                    "R": R_words,
                })
        if len(split_entries) < 2:
            continue
        consec_pairs = []
        consec_samepar = []
        for s_idx, ent in enumerate(split_entries):
            nxt_line_i = ent["line_idx_in_pg"] + 1
            if nxt_line_i in idx_map:
                s_nxt = idx_map[nxt_line_i]
                consec_pairs.append((s_idx, s_nxt))
                if ent["par"] == split_entries[s_nxt]["par"]:
                    consec_samepar.append((s_idx, s_nxt))
        # Build contiguous blocks of once-split lines for column-wise prose layout
        blocks = []
        cur = []
        prev_li = None
        for s_idx, ent in enumerate(split_entries):
            if prev_li is not None and ent["line_idx_in_pg"] == prev_li + 1:
                cur.append(s_idx)
            else:
                if cur:
                    blocks.append(cur)
                cur = [s_idx]
            prev_li = ent["line_idx_in_pg"]
        if cur:
            blocks.append(cur)

        pages_data.append({
            "pg": pg,
            "cell": split_entries[0]["cell"],
            "entries": split_entries,
            "consec_pairs": consec_pairs,
            "consec_samepar": consec_samepar,
            "blocks": blocks,
        })
    return toks, gaps, lines, pages_data


def pair_c11(la, lb):
    """Return (exact_rate, ed1_rate, comb_rate, raw_exact, raw_ed1)."""
    denom = len(la.nst) * len(lb.nst)
    if denom == 0:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    ex = float(sum(1 for t in la.first if t in lb.first))
    ed = 0.0
    for ta in la.nst:
        for tb in lb.nst:
            if C82.ed1(ta, tb):
                ed += 1.0
    return ex / denom, ed / denom, (ex + ed) / denom, ex, ed


def build_stoplist_from_pages(pages_data, n_stop=10):
    c = collections.Counter()
    for pd in pages_data:
        for e in pd["entries"]:
            for w in e["L"]:
                c[tuple(w)] += 1
            for w in e["R"]:
                c[tuple(w)] += 1
    return frozenset(w for w, _ in c.most_common(n_stop))


def evaluate_split_order(pages_data, stop=None, R_perm=399, R_flip=5000, seed=124,
                         consec_key="consec_pairs", require_consec_for_sl=False):
    """Evaluate SL, SS (SS_L, SS_R), and CR (CR_wrap, CR_far) against within-page
    side-preserving permutation null, plus paired page-level sign-flip contrasts."""
    if stop is None:
        stop = build_stoplist_from_pages(pages_data, n_stop=10)

    # Precompute per-page pairwise matrices (L x R, L x L, R x R) for all 3 metrics: comb, ed1, exact
    pg_mats = []
    for pd in pages_data:
        ents = pd["entries"]
        m = len(ents)
        pairs = pd[consec_key]
        if m < 2 or len(pairs) == 0:
            continue
        Ls = [C82.Line(e["L"], stop) for e in ents]
        Rs = [C82.Line(e["R"], stop) for e in ents]

        # 3 channels: 0=comb_rate, 1=ed1_rate, 2=exact_rate, 3=raw_comb
        LR = np.zeros((4, m, m), dtype=np.float64)
        LL = np.zeros((4, m, m), dtype=np.float64)
        RR = np.zeros((4, m, m), dtype=np.float64)
        for i in range(m):
            for j in range(m):
                ex, ed, cb, rex, red = pair_c11(Ls[i], Rs[j])
                LR[:, i, j] = (cb, ed, ex, rex + red)
                if i != j:
                    ex, ed, cb, rex, red = pair_c11(Ls[i], Ls[j])
                    LL[:, i, j] = (cb, ed, ex, rex + red)
                    ex, ed, cb, rex, red = pair_c11(Rs[i], Rs[j])
                    RR[:, i, j] = (cb, ed, ex, rex + red)

        if require_consec_for_sl:
            sl_idx = np.array(sorted({i for a, b in pairs for i in (a, b)}), dtype=np.int64)
        else:
            sl_idx = np.arange(m, dtype=np.int64)
        pa = np.array([a for a, _ in pairs], dtype=np.int64)
        pb = np.array([b for _, b in pairs], dtype=np.int64)

        pg_mats.append({
            "pg": pd["pg"],
            "cell": pd["cell"],
            "m": m,
            "sl_idx": sl_idx,
            "pa": pa,
            "pb": pb,
            "LR": LR,
            "LL": LL,
            "RR": RR,
        })

    if not pg_mats:
        return {"na": True}

    rng = np.random.default_rng(seed)
    # Generate R_perm permutations of L and R indices per page
    # Note: for SL & CR, permuting R while holding L fixed is identical to permuting both;
    # permuting BOTH independently also handles LL and RR cleanly.
    n_sl = sum(len(pm["sl_idx"]) for pm in pg_mats)
    n_cp = sum(len(pm["pa"]) for pm in pg_mats)

    metrics = ("comb", "ed1", "exact", "raw_comb")
    out = {"n_pages": len(pg_mats), "n_sl_lines": int(n_sl), "n_consec_pairs": int(n_cp), "metrics": {}}

    # Pre-generate permutations per page so all metrics share the exact same permutation draws
    perms_L = []
    perms_R = []
    for pm in pg_mats:
        m = pm["m"]
        pL = np.argsort(rng.random((R_perm, m)), axis=1)
        pR = np.argsort(rng.random((R_perm, m)), axis=1)
        perms_L.append(pL)
        perms_R.append(pR)

    for ch, mname in enumerate(metrics):
        # Compute observed totals & per-page means
        obs_sum = {k: 0.0 for k in ("SL", "SS", "SS_L", "SS_R", "CR", "CR_wrap", "CR_far")}
        null_sums = {k: np.zeros(R_perm, dtype=np.float64) for k in obs_sum}
        pg_excess = {k: [] for k in ("SL", "SS", "CR", "SS_L", "SS_R", "CR_wrap", "CR_far")}

        for pm, pL, pR in zip(pg_mats, perms_L, perms_R):
            LR, LL, RR = pm["LR"][ch], pm["LL"][ch], pm["RR"][ch]
            sl_i, pa, pb = pm["sl_idx"], pm["pa"], pm["pb"]

            # Observed on this page
            o_sl = LR[sl_i, sl_i].sum()
            o_ssl = LL[pa, pb].sum()
            o_ssr = RR[pa, pb].sum()
            o_crw = LR[pb, pa].sum()   # (L_{n+1}, R_n) == wrap adjacency R_n -> L_{n+1}
            o_crf = LR[pa, pb].sum()   # (L_n, R_{n+1}) == far diagonal

            obs_sum["SL"] += o_sl
            obs_sum["SS_L"] += o_ssl
            obs_sum["SS_R"] += o_ssr
            obs_sum["SS"] += (o_ssl + o_ssr)
            obs_sum["CR_wrap"] += o_crw
            obs_sum["CR_far"] += o_crf
            obs_sum["CR"] += (o_crw + o_crf)

            # Null on this page (vectorized over R_perm!)
            n_sl_v = LR[pL[:, sl_i], pR[:, sl_i]].sum(axis=1)
            n_ssl_v = LL[pL[:, pa], pL[:, pb]].sum(axis=1)
            n_ssr_v = RR[pR[:, pa], pR[:, pb]].sum(axis=1)
            n_crw_v = LR[pL[:, pb], pR[:, pa]].sum(axis=1)
            n_crf_v = LR[pL[:, pa], pR[:, pb]].sum(axis=1)

            null_sums["SL"] += n_sl_v
            null_sums["SS_L"] += n_ssl_v
            null_sums["SS_R"] += n_ssr_v
            null_sums["SS"] += (n_ssl_v + n_ssr_v)
            null_sums["CR_wrap"] += n_crw_v
            null_sums["CR_far"] += n_crf_v
            null_sums["CR"] += (n_crw_v + n_crf_v)

            # Per-page mean excess (weighted by pairs on page when pairing across pages)
            k_sl = len(sl_i)
            k_cp = len(pa)
            pg_excess["SL"].append((o_sl - n_sl_v.mean()) / k_sl)
            pg_excess["SS"].append(((o_ssl + o_ssr) - (n_ssl_v + n_ssr_v).mean()) / (2 * k_cp))
            pg_excess["CR"].append(((o_crw + o_crf) - (n_crw_v + n_crf_v).mean()) / (2 * k_cp))
            pg_excess["SS_L"].append((o_ssl - n_ssl_v.mean()) / k_cp)
            pg_excess["SS_R"].append((o_ssr - n_ssr_v.mean()) / k_cp)
            pg_excess["CR_wrap"].append((o_crw - n_crw_v.mean()) / k_cp)
            pg_excess["CR_far"].append((o_crf - n_crf_v.mean()) / k_cp)

        denoms = {"SL": n_sl, "SS": 2 * n_cp, "SS_L": n_cp, "SS_R": n_cp,
                  "CR": 2 * n_cp, "CR_wrap": n_cp, "CR_far": n_cp}
        res_m = {}
        for k in obs_sum:
            d = denoms[k]
            o = obs_sum[k] / d
            nv = null_sums[k] / d
            mu = float(nv.mean())
            sd = float(nv.std(ddof=1))
            z = (o - mu) / sd if sd > 0 else 0.0
            p = (1 + int((nv >= o - 1e-12).sum())) / (R_perm + 1)
            res_m[k] = {
                "obs": float(o),
                "null_mean": mu,
                "null_sd": sd,
                "excess": float(o - mu),
                "ratio": float(o / mu) if mu > 0 else None,
                "z": float(z),
                "p": float(p),
            }

        hp = holm_dict({k: res_m[k]["p"] for k in ("SL", "SS", "CR")})
        for k, pv in hp.items():
            res_m[k]["p_holm"] = pv

        # Paired page-level sign-flip contrasts
        def sign_flip(a_list, b_list):
            diff = np.asarray(a_list) - np.asarray(b_list)
            obs_d = float(diff.mean())
            signs = rng.choice([-1.0, 1.0], size=(R_flip, len(diff)))
            null_d = (signs * diff[None, :]).mean(axis=1)
            sd_d = float(null_d.std(ddof=1))
            p_gt = (1 + int((null_d >= obs_d - 1e-12).sum())) / (R_flip + 1)
            p_lt = (1 + int((null_d <= obs_d + 1e-12).sum())) / (R_flip + 1)
            return {
                "diff": obs_d,
                "z": float(obs_d / sd_d) if sd_d > 0 else 0.0,
                "p_a_gt_b": float(p_gt),
                "p_b_gt_a": float(p_lt),
                "p_two_sided": float(min(1.0, 2 * min(p_gt, p_lt))),
            }

        contrasts = {
            "SL_vs_SS": sign_flip(pg_excess["SL"], pg_excess["SS"]),
            "SS_vs_CR": sign_flip(pg_excess["SS"], pg_excess["CR"]),
            "SL_vs_CR": sign_flip(pg_excess["SL"], pg_excess["CR"]),
            "CR_wrap_vs_CR_far": sign_flip(pg_excess["CR_wrap"], pg_excess["CR_far"]),
        }

        # Preregistered classification rule
        sl_sig = res_m["SL"]["p_holm"] < 0.05
        ss_sig = res_m["SS"]["p_holm"] < 0.05
        ss_gt_sl = contrasts["SL_vs_SS"]["p_b_gt_a"] < 0.05
        ss_gt_cr = contrasts["SS_vs_CR"]["p_a_gt_b"] < 0.05
        sl_gt_cr = contrasts["SL_vs_CR"]["p_a_gt_b"] < 0.05

        if ss_sig and ss_gt_sl and ss_gt_cr:
            cls_label = "TWO_COLUMNS"
        elif sl_sig and (not ss_gt_sl) and (sl_gt_cr or (ss_sig and not ss_gt_cr)):
            cls_label = "ROW_ACROSS"
        elif sl_sig or ss_sig:
            cls_label = "BOTH_AMBIGUOUS"
        else:
            cls_label = "UNRELATED"

        out["metrics"][mname] = {
            "geometries": res_m,
            "contrasts": contrasts,
            "verdict": cls_label,
        }

    return out


# ------------------------------------------------------------------ Control Generators
def load_prose_words(name):
    ft = L.load_full_text(name)
    return [tuple(w) for ln in ft for w in ln["w"] if w]


def lay_prose_on_layout(pages_data, prose_words, mode, seed):
    """Lay real prose onto the exact Voynich split-line layout either row-wise or column-wise."""
    rng = random.Random(seed)
    N = len(prose_words)
    p = rng.randrange(N)
    out = []
    for pd in pages_data:
        ents = [dict(e) for e in pd["entries"]]
        if mode == "row":
            for e in ents:
                nL, nR = len(e["L"]), len(e["R"])
                e["L"] = [prose_words[(p + k) % N] for k in range(nL)]
                p = (p + nL) % N
                e["R"] = [prose_words[(p + k) % N] for k in range(nR)]
                p = (p + nR) % N
        elif mode == "col":
            for blk in pd["blocks"]:
                # Fill all L segments in contiguous split block top-to-bottom, then all R segments
                for s_idx in blk:
                    nL = len(ents[s_idx]["L"])
                    ents[s_idx]["L"] = [prose_words[(p + k) % N] for k in range(nL)]
                    p = (p + nL) % N
                for s_idx in blk:
                    nR = len(ents[s_idx]["R"])
                    ents[s_idx]["R"] = [prose_words[(p + k) % N] for k in range(nR)]
                    p = (p + nR) % N
        else:
            raise ValueError(mode)
        out.append(dict(pd, entries=ents))
    return out


def shuffle_voynich_segments(pages_data, seed):
    """Independently shuffle L segments and R segments within each page."""
    rng = random.Random(seed)
    out = []
    for pd in pages_data:
        Ls = [list(e["L"]) for e in pd["entries"]]
        Rs = [list(e["R"]) for e in pd["entries"]]
        rng.shuffle(Ls)
        rng.shuffle(Rs)
        ents = [dict(e, L=Ls[i], R=Rs[i]) for i, e in enumerate(pd["entries"])]
        out.append(dict(pd, entries=ents))
    return out


def plant_c11_on_layout(pages_data, stop, mode, copy_prob, seed):
    """Voynich-calibrated C11 power control: start from within-page shuffled Voynich segments
    and plant 1-edit variant copying at copy_prob along either row-wise or column-wise adjacency."""
    rng = random.Random(seed)
    shuf = shuffle_voynich_segments(pages_data, seed + 999)

    def copy_ed1(src_words, dst_words):
        cand = [w for w in src_words if tuple(w) not in stop and len(w) >= 2]
        if not cand or not dst_words:
            return
        w = list(rng.choice(cand))
        # Generate a 1-edit variant using sim37.edit
        w2 = None
        for _ in range(10):
            cand2 = sim37.edit(rng, list(w))
            if cand2 and tuple(cand2) != tuple(w) and tuple(cand2) not in stop:
                w2 = tuple(cand2)
                break
        if w2 is None:
            w2 = tuple(w)
        j = rng.randrange(len(dst_words))
        dst_words[j] = w2

    for pd in shuf:
        ents = pd["entries"]
        if mode == "row":
            # Same-line L_n -> R_n coupling + adjacent-line coupling (matching C11 line-level)
            for e in ents:
                if rng.random() < copy_prob:
                    copy_ed1(e["L"], e["R"])
            for a, b in pd["consec_pairs"]:
                if rng.random() < copy_prob * 0.5:
                    # Copy from full line a into full line b (random side)
                    src = ents[a]["L"] + ents[a]["R"]
                    dst = ents[b]["L"] if rng.random() < 0.6 else ents[b]["R"]
                    copy_ed1(src, dst)
        elif mode == "col":
            # Strictly same-side consecutive coupling: L_n -> L_{n+1} and R_n -> R_{n+1}
            for a, b in pd["consec_pairs"]:
                if rng.random() < copy_prob:
                    copy_ed1(ents[a]["L"], ents[b]["L"])
                if rng.random() < copy_prob:
                    copy_ed1(ents[a]["R"], ents[b]["R"])
        else:
            raise ValueError(mode)
    return shuf


def summarize_seeds(runs, expected_label):
    n = len(runs)
    verdicts = collections.Counter(r["metrics"]["comb"]["verdict"] for r in runs)
    ed1_verdicts = collections.Counter(r["metrics"]["ed1"]["verdict"] for r in runs)
    mean_sl = float(np.mean([r["metrics"]["comb"]["geometries"]["SL"]["ratio"] for r in runs]))
    mean_ss = float(np.mean([r["metrics"]["comb"]["geometries"]["SS"]["ratio"] for r in runs]))
    mean_cr = float(np.mean([r["metrics"]["comb"]["geometries"]["CR"]["ratio"] for r in runs]))
    mean_ed1_sl = float(np.mean([r["metrics"]["ed1"]["geometries"]["SL"]["ratio"] for r in runs]))
    mean_ed1_ss = float(np.mean([r["metrics"]["ed1"]["geometries"]["SS"]["ratio"] for r in runs]))
    mean_ed1_cr = float(np.mean([r["metrics"]["ed1"]["geometries"]["CR"]["ratio"] for r in runs]))
    return {
        "n_seeds": n,
        "expected": expected_label,
        "match_rate_comb": verdicts[expected_label] / n,
        "match_rate_ed1": ed1_verdicts[expected_label] / n,
        "verdicts_comb": dict(verdicts),
        "verdicts_ed1": dict(ed1_verdicts),
        "mean_comb_ratios": {"SL": round(mean_sl, 4), "SS": round(mean_ss, 4), "CR": round(mean_cr, 4)},
        "mean_ed1_ratios": {"SL": round(mean_ed1_sl, 4), "SS": round(mean_ed1_ss, 4), "CR": round(mean_ed1_cr, 4)},
    }


def main():
    t0 = time.time()
    print("=== Round 124 Controls & Power Pilot (BEFORE Voynich) ===", flush=True)
    _, _, _, pages_data = extract_split_layout()
    voy_stop = build_stoplist_from_pages(pages_data, n_stop=10)
    la_words = load_prose_words("latin_bede")
    it_words = load_prose_words("italian_prose")

    summary = {"pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"), "controls": {}}

    # 1. Prose row-wise & column-wise (15 seeds each)
    for cname, words, mode, exp in (
        ("PC-ROW-LA", la_words, "row", "ROW_ACROSS"),
        ("PC-COL-LA", la_words, "col", "TWO_COLUMNS"),
        ("PC-ROW-IT", it_words, "row", "ROW_ACROSS"),
        ("PC-COL-IT", it_words, "col", "TWO_COLUMNS"),
    ):
        runs = []
        for s in range(15):
            pd_sim = lay_prose_on_layout(pages_data, words, mode, 124000 + seed_of(cname, s) % 10000)
            r = evaluate_split_order(pd_sim, stop=None, R_perm=399, R_flip=3000, seed=124100 + s)
            runs.append(r)
        st = summarize_seeds(runs, exp)
        summary["controls"][cname] = st
        print(f"{cname}: match_comb={st['match_rate_comb']:.2f} match_ed1={st['match_rate_ed1']:.2f} "
              f"comb_ratios={st['mean_comb_ratios']} verdicts={st['verdicts_comb']}", flush=True)

    # 2. Real line-coupled text (Round 80 inventories / herbal_entries) laid row-wise vs column-wise
    if not (BASE / "data79").exists() and (MAIN_REPO / "data79").exists():
        C80.BASE = MAIN_REPO
    T80 = C80.build_all() if (C80.BASE / "data79/lines/tang_pinyin.json").exists() else {}
    for tkey in ("inventories", "herbal_entries"):
        if tkey not in T80:
            continue
        t_words = [tuple(w) for ln in T80[tkey][1] for w in ln["words"] if w]
        for mode, exp in (("row", "ROW_ACROSS"), ("col", "TWO_COLUMNS")):
            cname = f"PC-{mode.upper()}-{tkey.upper()}"
            runs = []
            for s in range(15):
                pd_sim = lay_prose_on_layout(pages_data, t_words, mode, 124700 + seed_of(cname, s) % 10000)
                r = evaluate_split_order(pd_sim, stop=None, R_perm=399, R_flip=3000, seed=124800 + s)
                runs.append(r)
            st = summarize_seeds(runs, exp)
            summary["controls"][cname] = st
            print(f"{cname}: match_comb={st['match_rate_comb']:.2f} match_ed1={st['match_rate_ed1']:.2f} "
                  f"comb_ratios={st['mean_comb_ratios']} verdicts={st['verdicts_comb']}", flush=True)

    # 3. Voynich-calibrated C11 power controls at BOTH ~1.19x (exact C11 strength!) and ~1.55x
    for cname, mode, cp, exp in (
        ("PC-ROW-C11-119", "row", 0.065, "ROW_ACROSS"),
        ("PC-COL-C11-119", "col", 0.065, "TWO_COLUMNS"),
        ("PC-ROW-C11-STRONG", "row", 0.20, "ROW_ACROSS"),
        ("PC-COL-C11-STRONG", "col", 0.20, "TWO_COLUMNS"),
    ):
        runs = []
        for s in range(20):
            pd_sim = plant_c11_on_layout(pages_data, voy_stop, mode, cp, 124200 + seed_of(cname, s) % 10000)
            r = evaluate_split_order(pd_sim, stop=voy_stop, R_perm=399, R_flip=3000, seed=124300 + s)
            runs.append(r)
        st = summarize_seeds(runs, exp)
        summary["controls"][cname] = st
        print(f"{cname}: match_comb={st['match_rate_comb']:.2f} match_ed1={st['match_rate_ed1']:.2f} "
              f"comb_ratios={st['mean_comb_ratios']} ed1_ratios={st['mean_ed1_ratios']} "
              f"verdicts={st['verdicts_comb']}", flush=True)

    # 3. Negative control: real Voynich segments shuffled independently within page (20 seeds)
    runs = []
    for s in range(20):
        pd_sim = shuffle_voynich_segments(pages_data, 124500 + s)
        r = evaluate_split_order(pd_sim, stop=voy_stop, R_perm=399, R_flip=3000, seed=124600 + s)
        runs.append(r)
    st = summarize_seeds(runs, "UNRELATED")
    summary["controls"]["NC-SHUF-SEG"] = st
    print(f"NC-SHUF-SEG: match_comb={st['match_rate_comb']:.2f} match_ed1={st['match_rate_ed1']:.2f} "
          f"comb_ratios={st['mean_comb_ratios']} verdicts={st['verdicts_comb']}", flush=True)

    summary["elapsed_sec"] = round(time.time() - t0, 2)
    out_path = RES / "controls_pilot124.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(f"Saved {out_path} in {summary['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
