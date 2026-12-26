#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 128 (Round 83b) shared code (prereg scripts128/PREREG128_SQUEEZE_83B.md, #373).

Extends Round 83's positional-sign squeeze to:
  - Both initial (rate q) and final (rate p) positional alphabets (variants: key_key, key_let, let_let)
  - Full M11 metric profile adding unigram entropy h1 and effective inventory size n_sym99 (+ raw n_sym)
  - Three source arms: IT (Italian prose), LA (abbreviated Bede), ACC (line-coupled Durham accounts)
  - TTR-matched interleaved block split for controls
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
import re
import sys
import zlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts10", "scripts53", "scripts76", "scripts80", "scripts83"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L10  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L10.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L10.DATA = str(MAIN_REPO / "data10")

import common76 as C76  # noqa: E402
import common83 as K83  # noqa: E402

RES = BASE / "results128"
RES.mkdir(exist_ok=True)

CORE6 = ["h2", "h1", "wl", "F1", "edge", "n_sym99"]
CORE7 = ["h2", "h1", "wl", "ttr", "F1", "edge", "n_sym99"]
DEFAULT_TOL = {
    "h2": 0.15,
    "h1": 0.15,
    "wl": 0.25,
    "ttr": 0.04,
    "F1": 0.03,
    "edge": 0.04,
    "n_sym99": 4.0,
    "cpl": 0.06,
}


def voynich_halves():
    """Split voynich_running 10b into FIT and EVAL quire halves (matching Round 76/83)."""
    toks = L10.load_corpus("voynich_running", version="10b")
    # Deterministic page-alternating quire-like halves matching Round 76/83
    pages = []
    seen = set()
    for t in toks:
        if t["pg"] not in seen:
            seen.add(t["pg"])
            pages.append(t["pg"])
    fit_p = set(pages[::2])
    return {
        "fit": [t for t in toks if t["pg"] in fit_p],
        "eval": [t for t in toks if t["pg"] not in fit_p],
    }


def metrics_word11(t, skel=None):
    """Fast word-level metrics: h2, h1, wl, ttr, hapax, dbl, F1, edge, n_sym, n_sym99."""
    sym = t.sym
    lens = t.lens
    wid = t.wid
    n_tok = len(lens)
    cnt = np.bincount(sym)
    p = cnt[cnt > 0].astype(np.float64)
    p /= p.sum()
    h1 = float(-(p * np.log2(p)).sum())
    n_sym = int(len(p))
    cs = np.cumsum(np.sort(p)[::-1])
    n_sym99 = int(np.searchsorted(cs, 0.99) + 1)

    h2 = float(C76.h2(sym))
    wl = float(lens.mean())
    wcnt = np.bincount(wid)
    n_types = int((wcnt > 0).sum())
    ttr = float(n_types / n_tok)
    hapax = float((wcnt == 1).sum() / max(1, n_types))
    dbl = float((sym[1:] == sym[:-1]).mean()) if len(sym) > 1 else 0.0
    f1 = float(np.mean(C76.f1_folds(t)))
    edge = float(C76.edge_lockin(sym, lens))
    return {
        "h2": h2, "h1": h1, "wl": wl, "ttr": ttr, "hapax": hapax,
        "dbl": dbl, "F1": f1, "edge": edge, "n_sym": float(n_sym), "n_sym99": float(n_sym99),
    }


def metrics_full11(t, skel, n_null_cpl=100):
    m = metrics_word11(t, skel)
    laid = C76.lay(skel, [[f"s{x}" for x in w] for w in K83.text_units(t)[:skel.n]])
    lm = K83.line_metrics(laid, n_null=n_null_cpl)
    m.update(lm)
    return m


def token_metrics_full11(tokens, n_null_cpl=150):
    sk = C76.Skel(tokens)
    t = C76.text_from_tokens(tokens)
    m = metrics_word11(t, sk)
    m.update(K83.line_metrics(tokens, n_null=n_null_cpl))
    return m


class DualSource:
    """Fast vectorized squeeze supporting BOTH initial (rate q) and final (rate p) positional signs."""
    def __init__(self, words, alpha, tok_seed=12801):
        self.alpha = list(alpha)
        self.n_alpha = len(self.alpha)
        ix = {c: i for i, c in enumerate(self.alpha)}
        keys = ["\x1f".join(w) for w in words]
        types = sorted(set(keys))
        tix = {k: i for i, k in enumerate(types)}
        self.tt = np.array([tix[k] for k in keys], dtype=np.int64)
        tw = [k.split("\x1f") for k in types]
        self.tl = np.array([len(w) for w in tw], dtype=np.int64)
        self.maxlen = int(self.tl.max())
        M = np.full((len(types), self.maxlen), -1, dtype=np.int64)
        for i, w in enumerate(tw):
            M[i, :len(w)] = [ix[c] for c in w]
        self.M = M
        self.firstu = M[:, 0]
        self.lastu = M[np.arange(len(types)), self.tl - 1]
        self.lens = self.tl[self.tt]
        self.n_words = len(self.lens)
        rows = np.repeat(self.tt, self.lens)
        starts_w = np.cumsum(self.lens) - self.lens
        cols = np.arange(int(self.lens.sum())) - np.repeat(starts_w, self.lens)
        self.flat = rows * self.maxlen + cols
        self.starts = starts_w
        self.ends = np.cumsum(self.lens) - 1
        self.ge2 = (self.lens >= 2)
        rng = np.random.default_rng(tok_seed)
        self.u_fin = rng.random(self.n_words)
        self.u_init = rng.random(self.n_words)
        self.letter_tokens = np.bincount(M[self.tt][M[self.tt] >= 0], minlength=self.n_alpha)
        self.R = np.random.default_rng(12800).integers(1, 2 ** 63, size=self.maxlen, dtype=np.uint64) | np.uint64(1)
        self.rowix = np.arange(len(types))

    def present(self):
        return np.nonzero(self.letter_tokens)[0]

    def squeeze(self, key, K, q, p, variant="key_key"):
        """Apply K-key squeeze + initial sign (rate q, len>=2) + final sign (rate p).
        variant:
          - 'key_key': initial = K + key[u0], final = 2K + key[u_last] (max 3K signs)
          - 'key_let': initial = K + key[u0], final = 2K + u_last
          - 'let_let': initial = K + u0,      final = K + n_alpha + u_last
        """
        S = np.where(self.M >= 0, key[np.maximum(self.M, 0)], -1)
        sym = S.ravel()[self.flat].copy()

        # Final positional sign (rate p)
        f_mask = self.u_fin < p
        if variant == "key_key":
            fin_vals = K + key[self.lastu]
            init_vals = 2 * K + key[self.firstu]
        elif variant == "key_let":
            fin_vals = K + self.lastu
            init_vals = K + self.n_alpha + key[self.firstu]
        elif variant == "let_let":
            fin_vals = K + self.lastu
            init_vals = K + self.n_alpha + self.firstu
        else:
            raise ValueError(variant)

        if np.any(f_mask):
            sym[self.ends[f_mask]] = fin_vals[self.tt[f_mask]]

        # Initial positional sign (rate q, words of length >= 2 so initial != final!)
        i_mask = (self.u_init < q) & self.ge2
        if np.any(i_mask):
            sym[self.starts[i_mask]] = init_vals[self.tt[i_mask]]

        # Compact symbol IDs & recompute word hashes
        _, sym = np.unique(sym, return_inverse=True)
        # Fast word ID via polynomial hash over squeezed tokens
        # Reshape into padded array of tokens
        # Faster: hash via tuple bytes or per-token sum using self.R
        # Build word hashes directly from flat sym
        tok_pos = np.arange(len(sym)) - np.repeat(self.starts, self.lens)
        h_tok = (sym.astype(np.uint64) + np.uint64(1)) * self.R[tok_pos]
        h_word = np.add.reduceat(h_tok, self.starts)
        _, wid = np.unique(h_word, return_inverse=True)
        return C76.Text(sym, self.lens, wid)


def load_arm_sources(voy_halves, wl_target):
    """Build FIT and EVAL DualSource objects for IT, LA, and line-coupled ACC (Durham accounts)."""
    sk_fit = C76.Skel(voy_halves["fit"])
    sk_eval = C76.Skel(voy_halves["eval"])
    arms = {}

    # IT and LA (interleaved block-matched halves from Round 83's word unitizers)
    for arm in ("IT", "LA"):
        words_by_h, info = K83.arm_words(arm, wl_target=wl_target)
        # Re-split concatenated words into TTR-matched interleaved blocks of 150 words so FIT and EVAL
        # share the same register & TTR (fixes Round 83's control half-mismatch!)
        all_w = words_by_h["fit"] + words_by_h["eval"]
        fit_w, eval_w = [], []
        blk = 150
        for b_i in range(0, len(all_w), blk):
            chunk = all_w[b_i:b_i + blk]
            if (b_i // blk) % 2 == 0:
                fit_w.extend(chunk)
            else:
                eval_w.extend(chunk)
        # Repeat if slightly short
        while len(fit_w) < sk_fit.n + 5000:
            fit_w = fit_w + fit_w
        while len(eval_w) < sk_eval.n + 5000:
            eval_w = eval_w + eval_w
        alpha = sorted({u for w in fit_w[:sk_fit.n + 5000] + eval_w[:sk_eval.n + 5000] for u in w})
        laid_fit = K83.lay_words(voy_halves["fit"], fit_w, gap=1)
        laid_eval = K83.lay_words(voy_halves["eval"], eval_w, gap=1)
        arms[arm] = {
            "fit": DualSource(laid_fit, alpha, tok_seed=12810 + (0 if arm == "IT" else 1)),
            "eval": DualSource(laid_eval, alpha, tok_seed=12820 + (0 if arm == "IT" else 1)),
            "alpha": alpha,
            "info": info,
        }

    # ACC: line-coupled medieval Durham accounts + Richmond inventories (entries laid line-by-line!)
    u63_path = MAIN_REPO / "data63/units63.json"
    u63 = {d["id"]: d for d in json.loads(u63_path.read_text())["docs"]}
    entries = []
    for doc_id in ("durham_accounts", "richmond_inventories"):
        for u in u63[doc_id]["units"]:
            if u["k"] == "entry" and u["t"]:
                ws = [re.sub(r"[^a-z]", "", w.lower()) for w in u["t"]]
                ws = [list(w) for w in ws if len(w) >= 1]
                if len(ws) >= 3:
                    entries.append(ws)

    # Interleave blocks of 12 consecutive entries between FIT and EVAL so BOTH preserve adjacent-entry
    # C11 coupling AND have matched TTR!
    fit_ents, eval_ents = [], []
    blk_e = 12
    for i in range(0, len(entries), blk_e):
        chunk = entries[i:i + blk_e]
        if (i // blk_e) % 2 == 0:
            fit_ents.extend(chunk)
        else:
            eval_ents.extend(chunk)

    def lay_entries_on_lines(tokens, ent_list):
        llens = K83.line_lengths(tokens)
        out = []
        ei = 0
        ne = len(ent_list)
        for n in llens:
            line_w = []
            while len(line_w) < n:
                e = ent_list[ei % ne]
                ei += 1
                need = n - len(line_w)
                if len(e) >= need:
                    line_w.extend(e[:need])
                else:
                    line_w.extend(e)
            out.extend(line_w[:n])
        return out

    laid_fit_acc = lay_entries_on_lines(voy_halves["fit"], fit_ents)
    laid_eval_acc = lay_entries_on_lines(voy_halves["eval"], eval_ents)
    alpha_acc = sorted({u for w in laid_fit_acc + laid_eval_acc for u in w})
    arms["ACC"] = {
        "fit": DualSource(laid_fit_acc, alpha_acc, tok_seed=12812),
        "eval": DualSource(laid_eval_acc, alpha_acc, tok_seed=12822),
        "alpha": alpha_acc,
        "info": {"n_entries_fit": len(fit_ents), "n_entries_eval": len(eval_ents),
                 "wl_fit": float(np.mean([len(w) for w in laid_fit_acc]))},
    }
    return arms, sk_fit, sk_eval


def balanced_partition(rng, n_alpha, K):
    """Balanced random partition of n_alpha letters into K keys."""
    K_eff = min(K, n_alpha)
    key = np.arange(n_alpha, dtype=np.int64) % K_eff
    rng.shuffle(key)
    return key


def score_against_target(m, target, tol=DEFAULT_TOL, keys=CORE6):
    z = {k: (m[k] - target[k]) / tol[k] for k in keys}
    rms = float(np.sqrt(np.mean([v * v for v in z.values()])))
    max_abs = float(max(abs(v) for v in z.values()))
    all_ok = all(abs(v) <= 1.0 for v in z.values())
    return rms, max_abs, all_ok, z


def fit_partition(src_fit, K, q, p, variant, target_fit, tol=DEFAULT_TOL, keys=CORE6,
                  n_restarts=15, n_steps=45, seed=128):
    """Optimize K-key partition on FIT only via random restarts + greedy coordinate descent."""
    rng = np.random.default_rng(seed)
    K_eff = min(K, src_fit.n_alpha)
    pres = src_fit.present()
    best_rms = 1e9
    best_key = None
    best_m = None

    for r in range(n_restarts):
        key = balanced_partition(rng, src_fit.n_alpha, K_eff)
        t = src_fit.squeeze(key, K_eff, q, p, variant=variant)
        m = metrics_word11(t)
        rms, _, _, _ = score_against_target(m, target_fit, tol, keys)
        if rms < best_rms:
            best_rms, best_key, best_m = rms, key.copy(), m

    # Greedy local refinement on best restart
    cur_key = best_key.copy()
    cur_rms = best_rms
    cur_m = best_m
    for _ in range(n_steps):
        u = int(rng.choice(pres))
        old_k = int(cur_key[u])
        new_k = int(rng.integers(0, K_eff))
        if new_k == old_k:
            continue
        cur_key[u] = new_k
        t = src_fit.squeeze(cur_key, K_eff, q, p, variant=variant)
        m = metrics_word11(t)
        rms, _, _, _ = score_against_target(m, target_fit, tol, keys)
        if rms < cur_rms:
            cur_rms, cur_m = rms, m
        else:
            cur_key[u] = old_k
    return cur_key, cur_rms, cur_m
