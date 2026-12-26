#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 121 Step 1 — Controls & Power Pilot (NO Voynich coupling numbers computed here!).

Tests positive controls (P1 sequential cross-page copy, P2 sight-only facing copy,
P3 cross-page vocabulary drift, P4 bifolium conjugate copy) and negative controls
(N1 within-stratum page-shuffled Voynich, N2 line-independent within-page generator)
on the exact corpus-10b Voynich (quire, hand, currier, page, line) skeleton.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import collections
import json
import math
import pathlib
import re
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts80"))
sys.path.insert(0, str(BASE / "scripts82"))

import lib10
for _k, _p in list(lib10.CORPORA_FILES.items()):
    if not pathlib.Path(_p).exists():
        _cand = MAIN_REPO / "data10" / pathlib.Path(_p).name
        if _cand.exists():
            lib10.CORPORA_FILES[_k] = _cand

import common80 as C80
import common82 as C82

OUT_DIR = BASE / "results121"
OUT_DIR.mkdir(exist_ok=True)
SEED = 12101


def load_voynich_pages_and_meta():
    """Return ordered list of pages, per-page lines, codicology metadata, and junction index sets."""
    voy = C80.lines_from_tokens(lib10.load_corpus("voynich_running", version="10b"))
    by_pg = collections.OrderedDict()
    for l in voy:
        by_pg.setdefault(l["pg"], []).append(l)

    cod = json.load(open(BASE / "results42" / "codicology.json"))
    pg_meta = {}
    for q, qd in cod["quires"].items():
        for b_str, leaves in qd["bifolia"].items():
            b = int(b_str)
            for lf in leaves:
                h = lf["hands"][0] if lf["hands"] else None
                lg = lf["lang"][0] if lf["lang"] else None
                for p in lf["pages"]:
                    pg_meta[p] = dict(quire=q, bif=b, leaf=lf["leaf"], hand=h, lang=lg)

    pages = [p for p in by_pg.keys() if p in pg_meta]
    pg_idx = {p: i for i, p in enumerate(pages)}

    def folio_num(p):
        m = re.match(r"^f(\d+)([rv])", p)
        return (int(m.group(1)), m.group(2)) if m else None

    # Build strata: (quire, hand, currier) and raw (quire,)
    strata_qhl = collections.defaultdict(list)
    strata_q = collections.defaultdict(list)
    for i, p in enumerate(pages):
        m = pg_meta[p]
        strata_qhl[(m["quire"], m["hand"], m["lang"])].append(i)
        strata_q[(m["quire"],)].append(i)

    def build_junctions(require_same_hl=True):
        facing, turns, next_seq = [], [], []
        for i in range(len(pages) - 1):
            p1, p2 = pages[i], pages[i + 1]
            m1, m2 = pg_meta[p1], pg_meta[p2]
            if m1["quire"] != m2["quire"]:
                continue
            if require_same_hl and (m1["hand"] != m2["hand"] or m1["lang"] != m2["lang"]):
                continue
            f1, f2 = folio_num(p1), folio_num(p2)
            if not f1 or not f2:
                continue
            if f1[1] == "v" and f2[1] == "r" and f2[0] == f1[0] + 1:
                facing.append((i, i + 1))
                next_seq.append((i, i + 1))
            elif f1[1] == "r" and f2[1] == "v" and f2[0] == f1[0]:
                turns.append((i, i + 1))
                next_seq.append((i, i + 1))

        # Conjugate flat-sheet pairs (strictly non-adjacent so disjoint from facing!)
        by_bif = collections.defaultdict(list)
        for p in pages:
            by_bif[(pg_meta[p]["quire"], pg_meta[p]["bif"])].append(p)
        conj_nonadj = []
        for (q, b), ps in sorted(by_bif.items()):
            by_lf = collections.defaultdict(list)
            for p in ps:
                by_lf[pg_meta[p]["leaf"]].append(p)
            if len(by_lf) != 2:
                continue
            lfs = sorted(by_lf.keys())
            l1, l2 = by_lf[lfs[0]], by_lf[lfs[1]]
            l1r = [p for p in l1 if folio_num(p) and folio_num(p)[1] == "r"]
            l1v = [p for p in l1 if folio_num(p) and folio_num(p)[1] == "v"]
            l2r = [p for p in l2 if folio_num(p) and folio_num(p)[1] == "r"]
            l2v = [p for p in l2 if folio_num(p) and folio_num(p)[1] == "v"]
            for a in l1r:
                for b2 in l2v:
                    m1, m2 = pg_meta[a], pg_meta[b2]
                    if require_same_hl and (m1["hand"] != m2["hand"] or m1["lang"] != m2["lang"]):
                        continue
                    conj_nonadj.append((pg_idx[a], pg_idx[b2]))
            for a in l1v:
                for b2 in l2r:
                    f1, f2 = folio_num(a), folio_num(b2)
                    if f1 and f2 and f2[0] == f1[0] + 1:
                        continue  # center facing opening -> excluded from non-adjacent conjugate
                    m1, m2 = pg_meta[a], pg_meta[b2]
                    if require_same_hl and (m1["hand"] != m2["hand"] or m1["lang"] != m2["lang"]):
                        continue
                    conj_nonadj.append((pg_idx[a], pg_idx[b2]))
        return dict(facing=facing, turns=turns, conj_nonadj=conj_nonadj, next_seq=next_seq)

    return dict(
        voy=voy,
        pages=pages,
        by_pg=by_pg,
        pg_meta=pg_meta,
        strata_qhl=dict(strata_qhl),
        strata_q=dict(strata_q),
        junc_qhl=build_junctions(require_same_hl=True),
        junc_q=build_junctions(require_same_hl=False),
    )


def pair_c11_counts(la: C82.Line, lb: C82.Line) -> tuple[float, float]:
    """Return length-normalized (exact_rate, ed1_rate) per non-stop type pair |la.nst|*|lb.nst|."""
    denom = len(la.nst) * len(lb.nst)
    if denom == 0:
        return 0.0, 0.0
    ex = float(sum(1 for t in la.first if t in lb.first))
    ed = 0.0
    for ta in la.nst:
        for tb in lb.nst:
            if C82.ed1(ta, tb):
                ed += 1.0
    return ex / denom, ed / denom


def build_page_pair_matrices(page_lines: list[list[C82.Line]], strata: dict, k_list=(1, 2, 3), compute_whole: bool = True):
    """Precompute exact/ed1 coupling matrices between all pages within the same stratum.

    Returns dict of matrices of shape (N_pages, N_pages) for:
      - end_start[k]: mean C11 over (last k of A) x (first k of B)
      - far_ends[k]:  mean C11 over (first k of A) x (last k of B) [for Boundary Excess!]
      - same_pos:     mean C11 over matched relative line indices of A and B
      - whole:        mean C11 over all lines of A x all lines of B (capped to 10 evenly spaced lines for speed)
    Also stores separate exact & ed1 matrices for k=2.
    """
    N = len(page_lines)
    # Only need pairs (i, j) that share a stratum!
    same_stratum_pairs = []
    for idxs in strata.values():
        for a in idxs:
            for b in idxs:
                if a != b:
                    same_stratum_pairs.append((a, b))

    end_start = {k: np.zeros((N, N), dtype=np.float32) for k in k_list}
    far_ends = {k: np.zeros((N, N), dtype=np.float32) for k in k_list}
    end_start_ex2 = np.zeros((N, N), dtype=np.float32)
    end_start_ed2 = np.zeros((N, N), dtype=np.float32)
    same_pos = np.zeros((N, N), dtype=np.float32)
    whole = np.zeros((N, N), dtype=np.float32)

    # Cache line-pair (ex, ed) for lines in the same stratum? Simpler & fast: compute per ordered page pair.
    # For undirected matrices (same_pos, whole), compute once per a < b.
    undir_done = set()
    for a, b in same_stratum_pairs:
        la = page_lines[a]
        lb = page_lines[b]
        na, nb = len(la), len(lb)
        if na == 0 or nb == 0:
            continue
        # Cache small slices: first 3 and last 3 of a & b
        kmax = max(k_list)
        # End of a x Start of b
        for k in k_list:
            ea = la[max(0, na - k) :]
            sb = lb[: min(nb, k)]
            tot_ex = 0.0
            tot_ed = 0.0
            cnt = 0
            for x in ea:
                for y in sb:
                    ex, ed = pair_c11_counts(x, y)
                    tot_ex += ex
                    tot_ed += ed
                    cnt += 1
            end_start[k][a, b] = (tot_ex + tot_ed) / max(1, cnt)
            if k == 2:
                end_start_ex2[a, b] = tot_ex / max(1, cnt)
                end_start_ed2[a, b] = tot_ed / max(1, cnt)

            # Far ends: Start of a x End of b (same page pair, opposite edges!)
            sa = la[: min(na, k)]
            eb = lb[max(0, nb - k) :]
            tot = 0.0
            cnt = 0
            for x in sa:
                for y in eb:
                    ex, ed = pair_c11_counts(x, y)
                    tot += ex + ed
                    cnt += 1
            far_ends[k][a, b] = tot / max(1, cnt)

        if not compute_whole:
            continue
        key = (a, b) if a < b else (b, a)
        if key not in undir_done:
            undir_done.add(key)
            # Same relative position: map min(na, nb) paired lines
            m = min(na, nb)
            tot = 0.0
            for t in range(m):
                ia = int(round(t * (na - 1) / max(1, m - 1))) if m > 1 else 0
                ib = int(round(t * (nb - 1) / max(1, m - 1))) if m > 1 else 0
                ex, ed = pair_c11_counts(la[ia], lb[ib])
                tot += ex + ed
            sp_val = tot / max(1, m)
            same_pos[a, b] = same_pos[b, a] = sp_val

            # Whole-page baseline (sample up to 8 evenly spaced lines per page)
            sa_idx = np.unique(np.linspace(0, na - 1, min(na, 8)).round().astype(int))
            sb_idx = np.unique(np.linspace(0, nb - 1, min(nb, 8)).round().astype(int))
            tot = 0.0
            cnt = 0
            for ia in sa_idx:
                for ib in sb_idx:
                    ex, ed = pair_c11_counts(la[ia], lb[ib])
                    tot += ex + ed
                    cnt += 1
            w_val = tot / max(1, cnt)
            whole[a, b] = whole[b, a] = w_val

    return dict(
        end_start=end_start,
        far_ends=far_ends,
        end_start_ex2=end_start_ex2,
        end_start_ed2=end_start_ed2,
        same_pos=same_pos,
        whole=whole,
    )


def eval_junction_perm(M: np.ndarray, pairs: list[tuple[int, int]], strata: dict, rng: np.random.Generator, n_perm: int = 1000) -> dict:
    """Evaluate mean M[a, b] over `pairs` against `n_perm` within-stratum page permutations."""
    if not pairs:
        return dict(n_pairs=0, obs=0.0, null_mean=0.0, ratio=1.0, z=0.0, p=1.0)
    pa = np.array([a for a, _ in pairs], dtype=np.int32)
    pb = np.array([b for _, b in pairs], dtype=np.int32)
    obs = float(M[pa, pb].mean())

    # Pre-extract strata arrays with size >= 2
    s_lists = [np.array(idxs, dtype=np.int32) for idxs in strata.values() if len(idxs) >= 2]
    N = M.shape[0]
    perm = np.arange(N, dtype=np.int32)
    null = np.empty(n_perm, dtype=np.float64)
    for t in range(n_perm):
        perm[:] = np.arange(N)
        for arr in s_lists:
            perm[arr] = rng.permutation(arr)
        null[t] = M[perm[pa], perm[pb]].mean()
    nm = float(null.mean())
    ns = float(null.std())
    p = float((1 + np.sum(null >= obs - 1e-12)) / (n_perm + 1))
    return dict(
        n_pairs=len(pairs),
        obs=round(obs, 5),
        null_mean=round(nm, 5),
        null_sd=round(ns, 5),
        ratio=round(obs / nm, 4) if nm > 1e-9 else 1.0,
        z=round((obs - nm) / max(1e-9, ns), 3),
        p=round(p, 5),
    )


def eval_boundary_excess(end_M: np.ndarray, far_M: np.ndarray, pairs: list[tuple[int, int]], rng: np.random.Generator, n_perm: int = 2000) -> dict:
    """Paired sign-flip test of local boundary carry-over: end_M[a,b] - far_M[a,b] on identical page pairs."""
    if not pairs:
        return dict(n_pairs=0, diff=0.0, ratio=1.0, p=1.0)
    pa = np.array([a for a, _ in pairs], dtype=np.int32)
    pb = np.array([b for _, b in pairs], dtype=np.int32)
    e = end_M[pa, pb].astype(np.float64)
    f = far_M[pa, pb].astype(np.float64)
    d = e - f
    obs = float(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(d)))
    null = (signs * d[None, :]).mean(axis=1)
    p = float((1 + np.sum(null >= obs - 1e-12)) / (n_perm + 1))
    return dict(
        n_pairs=len(pairs),
        end_mean=round(float(e.mean()), 5),
        far_mean=round(float(f.mean()), 5),
        diff=round(obs, 5),
        ratio=round(float(e.mean() / max(1e-9, f.mean())), 4),
        p=round(p, 5),
    )


def mutate_word(w: list[str], rng: np.random.Generator, alphabet: list[str]) -> list[str]:
    """Apply a single random 1-edit mutation (sub/ins/del) to a glyph-token word."""
    w = list(w)
    op = int(rng.integers(0, 3))
    if op == 0 and len(w) >= 1:
        pos = int(rng.integers(0, len(w)))
        w[pos] = alphabet[int(rng.integers(0, len(alphabet)))]
    elif op == 1 and len(w) >= 2:
        pos = int(rng.integers(0, len(w)))
        w.pop(pos)
    else:
        pos = int(rng.integers(0, len(w) + 1))
        w.insert(pos, alphabet[int(rng.integers(0, len(alphabet)))])
    return w


def make_synthetic_control(
    base_page_words: list[list[list[list[str]]]],
    strata: dict,
    junc: dict,
    mode: str,
    rng: np.random.Generator,
    copy_rate: float = 0.22,
    drift_sigma: float = 0.15,
) -> list[list[list[list[str]]]]:
    """Build synthetic control pages on the exact Voynich (quire, hand, currier, page, line) skeleton.

    First shuffles pages within each (quire, hand, currier) stratum (destroying any real Voynich
    cross-page signal while preserving exact per-page vocabulary/length distributions!).
    Then plants the exact target cross-page mechanism cleanly:
      - 'neg_page_shuffle': pure within-stratum page shuffle (zero true cross-page coupling).
      - 'neg_line_indep':   words re-sampled independently per line from stratum vocabulary.
      - 'pos_seq_copy':     cross-page gsc3-style copy across ALL sequential junctions (facing + turn).
      - 'pos_sight_facing': cross-page copy ONLY across facing openings (a).
      - 'pos_state_turn':   cross-page copy ONLY across page turns (b).
      - 'pos_conj_bif':     cross-page copy ONLY across non-adjacent conjugate flat-sheet pairs (c).
      - 'pos_cross_drift':  smooth Gaussian vocabulary drift across sequential pages within stratum.
    """
    N = len(base_page_words)
    # Collect alphabet for 1-edit mutations
    alpha = sorted({g for pg in base_page_words for ln in pg for w in ln for g in w})

    # Start from a within-stratum page shuffle so NO real Voynich cross-page signal leaks into controls!
    perm = np.arange(N)
    for idxs in strata.values():
        arr = np.array(idxs, dtype=np.int32)
        perm[arr] = rng.permutation(arr)
    out = [[[list(w) for w in ln] for ln in base_page_words[perm[i]]] for i in range(N)]

    if mode == "neg_page_shuffle":
        return out

    if mode == "neg_line_indep":
        res = [None] * N
        for idxs in strata.values():
            pool = [w for i in idxs for ln in base_page_words[i] for w in ln]
            for i in idxs:
                res[i] = [[list(pool[int(rng.integers(0, len(pool)))]) for _ in ln] for ln in base_page_words[i]]
        return res

    if mode == "pos_cross_drift":
        # Continuous topic/vocabulary drift across pages in manuscript order inside each stratum
        res = [None] * N
        for idxs in strata.values():
            idxs_ord = sorted(idxs)
            pool = [tuple(w) for i in idxs_ord for ln in base_page_words[i] for w in ln]
            types = sorted(set(pool))
            u = {t: float(rng.random()) for t in types}
            tu = np.array([u[t] for t in pool])
            n_pg = len(idxs_ord)
            for rank, pi in enumerate(idxs_ord):
                x = (rank + 0.5) / max(1, n_pg)
                wt = np.exp(-((tu - x) ** 2) / (2.0 * drift_sigma ** 2)) + 1e-12
                wt /= wt.sum()
                pg_out = []
                for ln in base_page_words[pi]:
                    picks = rng.choice(len(pool), size=len(ln), replace=True, p=wt)
                    pg_out.append([list(pool[j]) for j in picks])
                res[pi] = pg_out
        return res

    # Planted local boundary copy-and-vary (gsc3-like: copies from last 3 lines of source page into first 3 lines of target page)
    target_pairs = {
        "pos_seq_copy": junc["next_seq"],
        "pos_sight_facing": junc["facing"],
        "pos_state_turn": junc["turns"],
        "pos_conj_bif": junc["conj_nonadj"],
    }[mode]

    # Calibrate copy_rate so implanted boundary coupling matches Voynich within-page C11 ratio (~1.19, ~1-2 tokens/line)
    for a, b in target_pairs:
        src_lines = out[a][-3:]
        src_pool = [w for ln in src_lines for w in ln if len(w) >= 2]
        if not src_pool:
            continue
        for li in range(min(3, len(out[b]))):
            ln = out[b][li]
            for wi in range(len(ln)):
                if rng.random() < copy_rate:
                    w0 = list(src_pool[int(rng.integers(0, len(src_pool)))])
                    # 50% exact copy, 50% 1-edit variant (matching R82 C11 mix!)
                    ln[wi] = w0 if rng.random() < 0.5 else mutate_word(w0, rng, alpha)
    return out


def words_to_lines(page_words, stop):
    return [[C82.Line(ln, stop) for ln in pg] for pg in page_words]


def main():
    t0 = time.time()
    data = load_voynich_pages_and_meta()
    pages = data["pages"]
    by_pg = data["by_pg"]
    strata = data["strata_qhl"]
    junc = data["junc_qhl"]
    stop = C80.stoplist(data["voy"])
    base_words = [[l["words"] for l in by_pg[p]] for p in pages]

    print("STRATA_QHL:", len(strata), "JUNCTIONS_QHL:", {k: len(v) for k, v in junc.items()})

    # Run 30 seeds per control (matching >=30-seed repo standard!)
    N_SEEDS = 30
    N_PERM_PILOT = 400
    modes = [
        "neg_page_shuffle",
        "neg_line_indep",
        "pos_seq_copy",
        "pos_sight_facing",
        "pos_state_turn",
        "pos_conj_bif",
        "pos_cross_drift",
    ]

    summary = {}
    for mi, mode in enumerate(modes):
        rng = np.random.default_rng(SEED + 100 * mi)
        hits = {k: 0 for k in ("facing", "turns", "conj_nonadj", "next_seq", "facing_bx", "turns_bx", "conj_bx")}
        ratios = {k: [] for k in ("facing", "turns", "conj_nonadj", "next_seq", "facing_bx", "turns_bx", "conj_bx")}
        for s in range(N_SEEDS):
            syn = make_synthetic_control(base_words, strata, junc, mode, rng, copy_rate=0.14, drift_sigma=0.18)
            pl = words_to_lines(syn, stop)
            mats = build_page_pair_matrices(pl, strata, k_list=(2,), compute_whole=False)
            M2 = mats["end_start"][2]
            F2 = mats["far_ends"][2]
            for jk in ("facing", "turns", "conj_nonadj", "next_seq"):
                r = eval_junction_perm(M2, junc[jk], strata, rng, n_perm=N_PERM_PILOT)
                ratios[jk].append(r["ratio"])
                if r["p"] < 0.05:
                    hits[jk] += 1
            for jk, bk in [("facing", "facing_bx"), ("turns", "turns_bx"), ("conj_nonadj", "conj_bx")]:
                bx = eval_boundary_excess(M2, F2, junc[jk], rng, n_perm=N_PERM_PILOT)
                ratios[bk].append(bx["ratio"])
                if bx["p"] < 0.05:
                    hits[bk] += 1
        summary[mode] = {
            k: dict(power_or_fpr=round(hits[k] / N_SEEDS, 3), mean_ratio=round(float(np.mean(ratios[k])), 4))
            for k in hits
        }
        print(f"\nCONTROL [{mode}]:")
        for k, v in summary[mode].items():
            print(f"  {k:14s}: rate(p<0.05)={v['power_or_fpr']:.3f}  mean_ratio={v['mean_ratio']:.4f}")

    gates = dict(
        neg_page_shuffle_ok=all(summary["neg_page_shuffle"][k]["power_or_fpr"] <= 0.16 for k in ("facing", "turns", "conj_nonadj")),
        neg_line_indep_ok=all(summary["neg_line_indep"][k]["power_or_fpr"] <= 0.16 for k in ("facing", "turns", "conj_nonadj")),
        pos_seq_copy_ok=summary["pos_seq_copy"]["next_seq"]["power_or_fpr"] >= 0.80 and summary["pos_seq_copy"]["turns"]["power_or_fpr"] >= 0.80,
        pos_sight_facing_ok=summary["pos_sight_facing"]["facing"]["power_or_fpr"] >= 0.80 and summary["pos_sight_facing"]["turns"]["power_or_fpr"] <= 0.16,
        pos_state_turn_ok=summary["pos_state_turn"]["turns"]["power_or_fpr"] >= 0.80 and summary["pos_state_turn"]["facing"]["power_or_fpr"] <= 0.16,
        pos_conj_bif_ok=summary["pos_conj_bif"]["conj_nonadj"]["power_or_fpr"] >= 0.80 and summary["pos_conj_bif"]["facing"]["power_or_fpr"] <= 0.16,
        pos_drift_elevates_whole_not_bx=summary["pos_cross_drift"]["next_seq"]["power_or_fpr"] >= 0.80 and summary["pos_cross_drift"]["turns_bx"]["power_or_fpr"] <= 0.24,
    )
    out = dict(
        seed=SEED,
        n_seeds=N_SEEDS,
        n_perm_pilot=N_PERM_PILOT,
        elapsed_s=round(time.time() - t0, 2),
        junction_counts_qhl={k: len(v) for k, v in junc.items()},
        controls=summary,
        gates=gates,
        all_gates_pass=all(gates.values()),
    )
    (OUT_DIR / "controls_pilot121.json").write_text(json.dumps(out, indent=2))
    print("\nGATES:", json.dumps(gates, indent=2))
    print("ALL_GATES_PASS:", out["all_gates_pass"], f"elapsed={out['elapsed_s']}s")


if __name__ == "__main__":
    main()
