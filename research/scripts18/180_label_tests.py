#!/usr/bin/env python3
"""Round 18, issue #106: label tests (word shape, sharing across sections, labels in running
text, repeats across pages, zodiac position alignment) with synthetic positive/negative controls.

Reads the ZL transliteration (cross-check: RF) from ledger/sources/voynich_nu_transliterations/.
Writes results18/labels.json.  No meanings are assigned to any word; everything is a number
against a null.  Single process, numpy only.

    python3 scripts18/180_label_tests.py [n_iter]
"""
import collections
import json
import math
import pathlib
import random
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

SRC = BASE / "ledger/sources/voynich_nu_transliterations"
OUT = BASE / "results18/labels.json"
N_ITER = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
SECS = ["zodiac", "biological", "pharmaceutical", "other"]


# ----------------------------------------------------------------------------------------
# Parsing (ZL / RF, IVTFF 2.0)
# ----------------------------------------------------------------------------------------
LINE_RE = re.compile(r"^<(f(\d+)[rv]\d*)\.(\d+),([^>]*)>\s*(.*)$")
ALT_RE = re.compile(r"\[([^\[\]:]*):([^\[\]]*)\]")


def section_of(n):
    if 67 <= n <= 73:
        return "zodiac"
    if 75 <= n <= 84:
        return "biological"
    if 87 <= n <= 102:
        return "pharmaceutical"
    return "other"


def units_of(w):
    out = []
    for piece in re.split(r"(@\d+;)", w):
        if not piece:
            continue
        if piece.startswith("@") and piece.endswith(";"):
            out.append(piece)
        else:
            out.extend(L.tokenize(piece))
    return out


def clean_text(text, alt, kind="P"):
    """In label lines '<->' joins the two halves of one label (word split across a gap, e.g. otor<->chy), unless a new
    label index <!NN> follows it (then it separates two labels); in paragraph lines '<->' is a word break.
    Other <...> are comments; [a:b] alternatives take reading 1 (alt: 2);
    {...} ligatures are unwrapped; '.' and ',' both split words (',' is an uncertain space)."""
    if kind == "L":
        text = re.sub(r"<->(?=<!\d+>)", ".", text).replace("<->", "")
    else:
        text = text.replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = ALT_RE.sub(lambda m: (m.group(2).split(":")[0] if alt else m.group(1)), text)
    return text.replace("{", "").replace("}", "")


def parse(path, alt=False):
    recs = []
    ring = 0
    for raw in open(path, encoding="utf-8", errors="replace"):
        if raw.startswith("#"):
            continue
        m = LINE_RE.match(raw.rstrip("\n"))
        if not m:
            continue
        panel, fnum, lnum, loc, text = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
        if len(loc) < 2:
            continue
        pos, kind, sub = loc[0], loc[1], loc[2:]
        if kind == "L" and sub.startswith("z") and pos == "@":
            ring += 1
        text = clean_text(text, alt, kind)
        for w in re.split(r"[.,\s]+", text):
            if not w:
                continue
            unc = any(c in w for c in "?!*")
            recs.append({"w": w, "u": units_of(w), "folio": re.match(r"f\d+[rv]", panel).group(0), "panel": panel,
                         "sec": section_of(fnum), "kind": kind, "sub": sub, "pos": pos, "line": lnum,
                         "ring": ring, "unc": unc})
    return recs


# ----------------------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------------------
def summ(obs, null):
    null = np.asarray(null, float)
    m, sd = float(null.mean()), float(null.std(ddof=1))
    return {"obs": float(obs), "null_mean": m, "null_sd": sd,
            "z": (float(obs) - m) / sd if sd > 1e-12 else None,
            "ratio": float(obs) / m if abs(m) > 1e-12 else None,
            "p_ge": (1 + int((null >= obs).sum())) / (len(null) + 1),
            "p_le": (1 + int((null <= obs).sum())) / (len(null) + 1)}


def pools_by_key(secs, lens, match_len=True):
    d = collections.defaultdict(list)
    for i, (s, l) in enumerate(zip(secs, lens)):
        d[(s, l) if match_len else s].append(i)
    return {k: np.array(v) for k, v in d.items()}


def resolve_key(pools, sec, ln, match_len=True):
    """nearest available length within the section; if the section is empty, any section."""
    if not match_len:
        return sec if sec in pools else None
    cand = [k for k in pools if k[0] == sec]
    if not cand:
        cand = list(pools)
    return min(cand, key=lambda k: (abs(k[1] - ln), k[1]))


class Data:
    """Label / paragraph tokens of one dataset (uncertain words dropped)."""

    def __init__(self, recs, para_kinds=("P",)):
        self.recs = recs
        ok = [r for r in recs if not r["unc"]]
        self.lab = [r for r in ok if r["kind"] == "L"]
        self.par = [r for r in ok if r["kind"] in para_kinds]
        self.vocab = {}
        for r in self.lab + self.par:
            self.vocab.setdefault(r["w"], len(self.vocab))
        self.words = list(self.vocab)
        self.units = {r["w"]: r["u"] for r in self.lab + self.par}


# ----------------------------------------------------------------------------------------
# Test 1: shape
# ----------------------------------------------------------------------------------------
VOY_PRED = {"o": lambda w: w.startswith("o"), "ok": lambda w: w.startswith("ok"), "ot": lambda w: w.startswith("ot"),
            "qo": lambda w: w.startswith("qo"), "ch": lambda w: w.startswith("ch"), "d": lambda w: w.startswith("d")}


def test_shape(D, preds, n_iter, seed, mode="tokens"):
    rng = np.random.default_rng(seed)
    if mode == "types":
        lab = sorted({(r["sec"], r["w"]) for r in D.lab})
        par = sorted({(r["sec"], r["w"]) for r in D.par})
        lab_items = [(s, len(D.units[w]), w) for s, w in lab]
        par_items = [(s, len(D.units[w]), w) for s, w in par]
    else:
        lab_items = [(r["sec"], len(r["u"]), r["w"]) for r in D.lab]
        par_items = [(r["sec"], len(r["u"]), r["w"]) for r in D.par]
    names = list(preds)
    F = np.array([[preds[n](w) for n in names] for _, _, w in par_items], float)
    plen = np.array([l for _, l, _ in par_items])
    psec = [s for s, _, _ in par_items]
    pools_ml = pools_by_key(psec, plen)
    pools_s = pools_by_key(psec, plen, match_len=False)
    maxL = max(max(l for _, l, _ in lab_items), int(plen.max())) + 1
    res = {}
    for subset in ["all"] + SECS:
        items = [it for it in lab_items if subset == "all" or it[0] == subset]
        if not items:
            continue
        n = len(items)
        obs_f = np.array([[preds[nm](w) for nm in names] for _, _, w in items], float).mean(0)
        # (A) matched on section and length
        sums = np.zeros((n_iter, len(names)))
        cnt = collections.Counter(resolve_key(pools_ml, s, l) for s, l, _ in items)
        for key, c in cnt.items():
            idx = pools_ml[key][rng.integers(0, len(pools_ml[key]), (n_iter, c))]
            sums += F[idx].sum(1)
        nullF = sums / n
        out = {"n": n, "shape": {nm: summ(obs_f[i], nullF[:, i]) for i, nm in enumerate(names)}}
        # (B) matched on section only -> length distribution
        hist = np.zeros((n_iter, maxL))
        pop = np.zeros(maxL)
        for s, c in collections.Counter(s for s, _, _ in items).items():
            key = resolve_key(pools_s, s, 0, match_len=False)
            idx = pools_s[key][rng.integers(0, len(pools_s[key]), (n_iter, c))]
            ln = plen[idx]
            hist += (ln[..., None] == np.arange(maxL)).sum(1)
            pop += c * np.bincount(plen[pools_s[key]], minlength=maxL)[:maxL] / len(pools_s[key])
        pop /= n
        olen = np.array([l for _, l, _ in items])
        ohist = np.bincount(olen, minlength=maxL)[:maxL] / n
        grid = np.arange(maxL)

        def stats(h):
            h = h / n
            return {"mean_len": (h * grid).sum(-1), "share_le3": h[..., :4].sum(-1), "share_ge7": h[..., 7:].sum(-1),
                    "tv_to_para": 0.5 * np.abs(h - pop).sum(-1)}
        o_st, n_st = stats(ohist * n), stats(hist)
        out["length"] = {k: summ(o_st[k], n_st[k]) for k in o_st}
        out["length_hist_labels"] = {int(i): float(ohist[i]) for i in range(maxL) if ohist[i] > 0}
        out["length_hist_para_sec_matched"] = {int(i): float(pop[i]) for i in range(maxL) if pop[i] > 0}
        res[subset] = out
    return res


# ----------------------------------------------------------------------------------------
# Test 2: sharing between sections
# ----------------------------------------------------------------------------------------
def es_sample(rng, w, k, n_iter, chunk=250):
    """Weighted sampling without replacement (Efraimidis-Spirakis), n_iter draws of k of m."""
    m = len(w)
    k = min(k, m)
    out = np.empty((n_iter, k), dtype=np.int64)
    for a in range(0, n_iter, chunk):
        b = min(n_iter, a + chunk)
        keys = -np.log(rng.random((b - a, m))) / w
        out[a:b] = np.argpartition(keys, k - 1, axis=1)[:, :k] if k < m else np.tile(np.arange(m), (b - a, 1))
    return out


def test_sharing(D, n_iter, seed, shape_pred=None, pool_kinds=("a", "b", "c", "d")):
    rng = np.random.default_rng(seed)
    types = {s: {r["w"] for r in D.lab if r["sec"] == s} for s in SECS}
    paraf = collections.Counter(r["w"] for r in D.par)
    allf = collections.Counter(r["w"] for r in D.par + D.lab)
    pools = {}
    if "a" in pool_kinds and shape_pred is not None:
        pools["a_para_shape_enforced"] = {w: c for w, c in paraf.items() if shape_pred(w)}
    if "b" in pool_kinds:
        pools["b_whole_vocab_freq"] = dict(allf)
    if "d" in pool_kinds:
        pools["d_uniform_types_" + ("para_shape_enforced" if shape_pred else "whole_vocab")] = {
            w: 1 for w in (paraf if shape_pred else allf) if (shape_pred is None or shape_pred(w))}
    pairs = [("biological", "pharmaceutical"), ("zodiac", "pharmaceutical"), ("zodiac", "biological"),
             ("other", "pharmaceutical"), ("other", "biological"), ("other", "zodiac")]
    res = {"set_sizes": {s: len(types[s]) for s in SECS}}
    for pname, pool in pools.items():
        bylen = collections.defaultdict(list)
        for w, c in pool.items():
            bylen[len(D.units.get(w) or units_of(w))].append((w, c))
        gid = {}
        draws = {}
        for s in SECS:
            hist = collections.Counter(len(D.units[w]) for w in types[s])
            cols = []
            for ln, k in hist.items():
                cand = bylen.get(ln) or bylen.get(min(bylen, key=lambda x: abs(x - ln)))
                ids = np.array([gid.setdefault(w, len(gid)) for w, _ in cand])
                wt = np.array([c for _, c in cand], float)
                sel = es_sample(rng, wt, k, n_iter)
                cols.append(ids[sel])
            draws[s] = np.concatenate(cols, 1)
        pres = {}
        for a, b in pairs:
            ov = sorted(types[a] & types[b])
            nul = np.array([np.intersect1d(draws[a][i], draws[b][i]).size for i in range(n_iter)])
            pres[f"{a}|{b}"] = {"required": (a, b) in pairs[:3], "overlap_words": ov, **summ(len(ov), nul)}
        res[pname] = {"pool_types": len(pool), "pairs": pres}
    if "c" in pool_kinds:  # label-section permutation: pool the label tokens of two sections, re-split at random
        toks = {s: np.array([D.vocab[r["w"]] for r in D.lab if r["sec"] == s]) for s in SECS}
        pres = {}
        for a, b in pairs:
            both = np.concatenate([toks[a], toks[b]])
            na = len(toks[a])
            ov = sorted(types[a] & types[b])
            nul = []
            for _ in range(n_iter):
                p = rng.permutation(both)
                nul.append(np.intersect1d(p[:na], p[na:]).size)
            pres[f"{a}|{b}"] = {"required": (a, b) in pairs[:3], "overlap_words": ov, **summ(len(ov), nul)}
        res["c_label_section_permutation"] = {"pool_types": None, "pairs": pres}
    return res


# ----------------------------------------------------------------------------------------
# Test 3: labels in running text (split-half null)
# ----------------------------------------------------------------------------------------
def test_in_text(D, n_iter, seed):
    rng = np.random.default_rng(seed)
    vid = D.vocab
    V = len(vid)
    # stem entries: word w of m units gives key (k, prefix_k) for k in max(3,m-4)..m
    keyid, ent_w, ent_k = {}, [], []
    for w, i in vid.items():
        u = D.units[w]
        for k in range(max(3, len(u) - 4), len(u) + 1):
            ent_w.append(i)
            ent_k.append(keyid.setdefault((k, tuple(u[:k])), len(keyid)))
    ent_w, ent_k = np.array(ent_w), np.array(ent_k)
    K = len(keyid)

    def stem_key(w):
        u = D.units[w]
        return keyid[(len(u) - 2, tuple(u[:len(u) - 2]))] if len(u) >= 5 else -1
    wlen = np.array([len(D.units[w]) for w in D.words])
    wstem = np.array([stem_key(w) for w in D.words])

    ptok = np.array([vid[r["w"]] for r in D.par])
    psec = [r["sec"] for r in D.par]
    pfol = [r["folio"] for r in D.par]
    folios = sorted(set(pfol))
    fidx = np.array([folios.index(f) for f in pfol])
    fsec = {f: s for f, s in zip(pfol, psec)}
    pools = pools_by_key(psec, wlen[ptok])
    res = {}
    for mode in ("tokens", "types"):
        if mode == "types":
            lab_items = sorted({(r["sec"], r["w"]) for r in D.lab})
        else:
            lab_items = [(r["sec"], r["w"]) for r in D.lab]
        lids = np.array([vid[w] for _, w in lab_items])
        keys = [resolve_key(pools, s, len(D.units[w])) for s, w in lab_items]
        cnt = collections.Counter(keys)
        n = len(lab_items)
        n5 = int((wlen[lids] >= 5).sum())
        full_in = np.zeros(V, bool)
        full_in[ptok] = True
        obs_full = float(full_in[lids].mean())
        obs_e, nul_e, obs_n, nul_n, obs_s, nul_s = [], [], [], [], [], []
        # folio halves within each section
        by_sec = collections.defaultdict(list)
        for f in folios:
            by_sec[fsec[f]].append(folios.index(f))
        for it in range(n_iter):
            inB_f = np.zeros(len(folios), bool)
            for s, fl in by_sec.items():
                p = rng.permutation(fl)
                inB_f[p[:len(p) // 2]] = True
            tokB = inB_f[fidx]
            inB = np.zeros(V, bool)
            inB[ptok[tokB]] = True
            mask = inB[ent_w]
            cntk = np.bincount(ent_k[mask], minlength=K)

            def near(ids):
                st = wstem[ids]
                has = st >= 0
                hit = np.zeros(len(ids), bool)
                hit[has] = (cntk[st[has]] - inB[ids[has]]) > 0
                return hit, has
            hit, has = near(lids)
            exact_o = inB[lids]
            obs_e.append(exact_o.mean())
            obs_n.append((exact_o | hit)[has].mean() if has.any() else np.nan)
            obs_s.append(hit[has].mean() if has.any() else np.nan)
            # pseudo labels from A tokens (A = not B), matched on section and length
            ex_sum, ne_sum, st_sum, h_cnt = 0, 0, 0, 0
            for key, c in cnt.items():
                pl = pools[key]
                a_mask = ~tokB[pl]
                cand = pl[a_mask] if a_mask.any() else pl
                if mode == "types":
                    cand = ptok[cand]
                    cand = np.unique(cand)
                    ids = cand[rng.integers(0, len(cand), c)]
                else:
                    ids = ptok[cand[rng.integers(0, len(cand), c)]]
                ex = inB[ids]
                ht, hs = near(ids)
                ex_sum += ex.sum()
                ne_sum += (ex | ht)[hs].sum()
                st_sum += ht[hs].sum()
                h_cnt += hs.sum()
            nul_e.append(ex_sum / n)
            nul_n.append(ne_sum / h_cnt if h_cnt else np.nan)
            nul_s.append(st_sum / h_cnt if h_cnt else np.nan)
        res[mode] = {"n_labels": n, "n_len_ge5": n5, "observed_share_in_full_para_text": obs_full,
                     "exact_in_other_half": paired(obs_e, nul_e),
                     "near_exact_or_stem2_len_ge5": paired(obs_n, nul_n),
                     "stem2_only_len_ge5": paired(obs_s, nul_s)}
    return res


def paired(o, nl):
    o, nl = np.array(o, float), np.array(nl, float)
    d = o - nl
    return {"obs_mean": float(np.nanmean(o)), "null_mean": float(np.nanmean(nl)), "null_sd": float(np.nanstd(nl, ddof=1)),
            "paired_diff_mean": float(np.nanmean(d)), "paired_diff_sd": float(np.nanstd(d, ddof=1)),
            "paired_z": float(np.nanmean(d) / np.nanstd(d, ddof=1)), "ratio": float(np.nanmean(o) / np.nanmean(nl)),
            "p_ge": (1 + int((d >= 0).sum())) / (len(d) + 1), "p_le": (1 + int((d <= 0).sum())) / (len(d) + 1)}


# ----------------------------------------------------------------------------------------
# Test 4: repeated labels across pages
# ----------------------------------------------------------------------------------------
def test_pairs(D, n_iter, seed, plant_pairs=None):
    rng = np.random.default_rng(seed)
    toks = [(r["folio"], r["sec"], D.vocab[r["w"]]) for r in D.lab]
    pages = sorted({f for f, _, _ in toks})
    pi = {f: i for i, f in enumerate(pages)}
    sec_of = {f: s for f, s, _ in toks}
    P = len(pages)
    V = len(D.vocab)
    page_of = np.array([pi[f] for f, _, _ in toks])
    wid = np.array([w for _, _, w in toks])

    def inc(page_of, wid):
        M = np.zeros((P, V), np.float32)
        M[page_of, wid] = 1
        return M
    M = inc(page_of, wid)
    S = M @ M.T
    iu = np.triu_indices(P, 1)
    obs = S[iu]
    obs_pairs = [(pages[a], pages[b], int(s)) for a, b, s in zip(iu[0], iu[1], obs) if s >= 2]
    res = {"n_pages": P, "n_label_tokens": len(toks)}
    sec_arr = np.array([sec_of[f] for f in pages])
    mph = (sec_arr[iu[0]] == "pharmaceutical") & (sec_arr[iu[1]] == "pharmaceutical")
    for nname in ("shuffle_all", "shuffle_within_section"):
        stats = {"pairs_ge2": [], "pairs_ge3": [], "max_shared": [], "pharma_pairs_ge2": [], "pharma_pairs_ge3": [], "pharma_max": []}
        pair_cnt = {(a, b): [] for a, b, _ in obs_pairs}
        for _ in range(n_iter):
            if nname == "shuffle_all":
                w2 = rng.permutation(wid)
            else:
                w2 = wid.copy()
                for s in SECS:
                    msk = np.array([sec_of[pages[p]] == s for p in page_of])
                    w2[msk] = rng.permutation(wid[msk])
            Sn = inc(page_of, w2)
            Sn = (Sn @ Sn.T)[iu]
            stats["pairs_ge2"].append((Sn >= 2).sum())
            stats["pairs_ge3"].append((Sn >= 3).sum())
            stats["max_shared"].append(Sn.max())
            stats["pharma_pairs_ge2"].append((Sn[mph] >= 2).sum())
            stats["pharma_pairs_ge3"].append((Sn[mph] >= 3).sum())
            stats["pharma_max"].append(Sn[mph].max())
            for (a, b, _), key in zip(obs_pairs, pair_cnt):
                pair_cnt[key].append(Sn[pairs_index(pi[a], pi[b], P)])
        r = {"observed": {"pairs_ge2": int((obs >= 2).sum()), "pairs_ge3": int((obs >= 3).sum()), "max_shared": int(obs.max()),
                          "pharma_pairs_ge2": int((obs[mph] >= 2).sum()), "pharma_pairs_ge3": int((obs[mph] >= 3).sum()),
                          "pharma_max": int(obs[mph].max()) if mph.any() else 0}}
        for k in stats:
            r[k] = summ(r["observed"][k], stats[k])
        r["null_P_any_pair_ge3"] = float(np.mean(np.array(stats["max_shared"]) >= 3))
        plist = []
        for a, b, s in sorted(obs_pairs, key=lambda x: -x[2]):
            pc = np.array(pair_cnt[(a, b)])
            shared = sorted({D.words[x] for x in np.nonzero((M[pi[a]] > 0) & (M[pi[b]] > 0))[0]})
            plist.append({"a": a, "b": b, "sec_a": sec_of[a], "sec_b": sec_of[b], "n_shared": s, "shared": shared,
                          "p_pair_specific": (1 + int((pc >= s).sum())) / (n_iter + 1),
                          "p_any_pair_in_null_ge_s": (1 + int((np.array(stats["max_shared"]) >= s).sum())) / (n_iter + 1)})
        r["pairs"] = plist
        res[nname] = r
    return res


def pairs_index(i, j, P):
    if i > j:
        i, j = j, i
    return i * P - i * (i + 1) // 2 + (j - i - 1)


# ----------------------------------------------------------------------------------------
# Test 5: zodiac label position alignment
# ----------------------------------------------------------------------------------------
def test_zodiac_align(D, n_iter, seed, sub_prefix="z"):
    rng = np.random.default_rng(seed)
    lines = collections.OrderedDict()
    for r in D.recs:
        if r["kind"] == "L" and r["sub"].startswith(sub_prefix):
            lines.setdefault((r["panel"], r["line"]), {"ring": r["ring"], "words": []})
            if not r["unc"]:
                lines[(r["panel"], r["line"])]["words"].append(r["w"])
    keys = list(lines)
    lid = {k: i for i, k in enumerate(keys)}
    panel_names = sorted({k[0] for k in keys})
    panel_id = np.array([panel_names.index(k[0]) for k in keys])
    ring_id = np.array([lines[k]["ring"] for k in keys])
    occ = collections.defaultdict(list)
    for k in keys:
        for w in lines[k]["words"]:
            occ[w].append(lid[k])
    pa, pb = [], []
    recurring = {}
    for w, ls in occ.items():
        if len({panel_id[l] for l in ls}) >= 2:
            recurring[w] = ls
            for i in range(len(ls)):
                for j in range(i + 1, len(ls)):
                    if panel_id[ls[i]] != panel_id[ls[j]]:
                        pa.append(ls[i]); pb.append(ls[j])
    pa, pb = np.array(pa, int), np.array(pb, int)
    res = {"n_panels": len(panel_names), "n_label_lines": len(keys), "n_recurring_words": len(recurring),
           "n_cross_panel_occurrence_pairs": int(len(pa))}
    if len(pa) == 0:
        return res

    def group_idx(group_id, perm):
        idx = np.zeros(len(keys), int)
        size = np.zeros(len(keys), int)
        for g in np.unique(group_id):
            m = np.nonzero(group_id == g)[0]
            idx[m] = rng.permutation(len(m)) if perm else np.arange(len(m))
            size[m] = len(m)
        return idx, size

    def stat(idx, size):
        eq = (idx[pa] == idx[pb]).mean()
        na = idx[pa] / np.maximum(size[pa] - 1, 1)
        nb = idx[pb] / np.maximum(size[pb] - 1, 1)
        return {"eq_index": eq, "mean_abs_norm_diff": np.abs(na - nb).mean()}
    for gname, gid in (("panel_index", panel_id), ("ring_index", ring_id)):
        idx, size = group_idx(gid, False)
        o = stat(idx, size)
        nulls = {k: [] for k in o}
        for _ in range(n_iter):
            i2, s2 = group_idx(gid, True)
            st = stat(i2, s2)
            for k in o:
                nulls[k].append(st[k])
        res[gname] = {k: summ(o[k], nulls[k]) for k in o}
    res["recurring_examples"] = {w: len(l) for w, l in sorted(recurring.items(), key=lambda x: -len(x[1]))[:15]}
    return res


# ----------------------------------------------------------------------------------------
# Synthetic labelled herbal (positive / negative controls)
# ----------------------------------------------------------------------------------------
def build_synth(planted, seed):
    rng = random.Random(seed)
    toks = L.load_corpus("latin_bede", seg="natural", latin_fold=True)
    words = [t["w"] for t in toks]
    freq = collections.Counter(words)
    names = sorted(w for w, c in freq.items() if w.endswith("us") and len(w) >= 5 and c >= 2 and (w[:-2] + "i") in freq)
    rng.shuffle(names)
    names = names[:400]
    nameset = set(names)
    core = names[:30]
    infl = lambda n: n[:-2] + rng.choice(["i", "o", "um", "is"])  # noqa: E731
    recs = []

    def add(w, folio, panel, sec, kind, sub="", pos="+", line=0, ring=0):
        recs.append({"w": w, "u": list(w), "folio": folio, "panel": panel, "sec": sec, "kind": kind, "sub": sub,
                     "pos": pos, "line": line, "ring": ring, "unc": False})

    layout = [("zodiac", 6, 12), ("biological", 14, 8), ("pharmaceutical", 16, 10), ("other", 8, 4)]
    pharma_folios = [f"p{i}r" for i in range(16)]
    planted_pairs = [(pharma_folios[2 * i], pharma_folios[2 * i + 1]) for i in range(4)] if planted else []
    forced = {}
    for a, b in planted_pairs:
        sh = rng.sample(names, 5)
        forced[a], forced[b] = sh, sh
    # negative control: running text is generated first, and labels are random tokens of the same section's running text
    pre_text, sec_pool = {}, collections.defaultdict(list)
    if not planted:
        for sec, nf, nl in layout:
            for f in range(nf):
                folio = {"zodiac": f"z{f}r", "biological": f"b{f}r", "pharmaceutical": f"p{f}r", "other": f"o{f}r"}[sec]
                start = rng.randrange(len(words) - 600)
                pre_text[folio] = words[start:start + 500]
                sec_pool[sec].extend((folio, i) for i in range(500))

    def take(sec):
        """label = a random token of the section's running text; that text slot is refilled with an independent random corpus
        token, so label and text are independent draws from one marginal"""
        folio_, i_ = rng.choice(sec_pool[sec])
        w_ = pre_text[folio_][i_]
        pre_text[folio_][i_] = words[rng.randrange(len(words))]
        return w_
    fixed_names = rng.sample(names, 5)
    fixed_idx = [0, 3, 5, 8, 11]
    for sec, nf, nl in layout:
        for f in range(nf):
            folio = {"zodiac": f"z{f}r", "biological": f"b{f}r", "pharmaceutical": f"p{f}r", "other": f"o{f}r"}[sec]
            panel = folio + "1"
            page_labels = []
            if sec == "zodiac":
                lab = [None] * nl
                if planted:
                    for n, i in zip(fixed_names, fixed_idx):
                        lab[i] = n
                for i in range(nl):
                    if lab[i] is None:
                        lab[i] = rng.choice(names) if planted else take(sec)
                if not planted:  # recurring words placed at random indices (no alignment)
                    pass
                page_labels = lab
            else:
                for _ in range(nl):
                    if planted:
                        page_labels.append(rng.choice(core) if sec in ("biological", "pharmaceutical") and rng.random() < 0.4 else rng.choice(names))
                    else:
                        page_labels.append(take(sec))
                if folio in forced:
                    page_labels[:5] = forced[folio]
            for i, w in enumerate(page_labels):
                add(w, folio, panel, sec, "L", "z" if sec == "zodiac" else "0", "@" if i == 0 else "&", i + 1, f + 1 if sec == "zodiac" else 0)
            if planted:
                start = rng.randrange(len(words) - 600)
                text = words[start:start + 500]
                text = [infl(w) if w in nameset else w for w in text]
                for w in page_labels:
                    if w in nameset:
                        for _ in range(2):
                            text.insert(rng.randrange(len(text)), infl(w))
            else:
                text = pre_text[folio]
            for i, w in enumerate(text):
                add(w, folio, panel, sec, "P", "0", "+", 100 + i // 8)
    return recs


# ----------------------------------------------------------------------------------------
def run_core(recs, preds, shape_pred, n_iter, seed, full=True, pool_kinds=("a", "b", "c", "d"), para_kinds=("P",), zod_prefix="z"):
    D = Data(recs, para_kinds)
    out = {"counts": {"label_tokens": len(D.lab), "label_types": len({r["w"] for r in D.lab}),
                      "para_tokens": len(D.par),
                      "label_tokens_by_section": dict(collections.Counter(r["sec"] for r in D.lab)),
                      "para_tokens_by_section": dict(collections.Counter(r["sec"] for r in D.par)),
                      "uncertain_excluded_label_tokens": sum(1 for r in recs if r["unc"] and r["kind"] == "L")}}
    out["test1_shape_tokens"] = test_shape(D, preds, n_iter, seed + 1, "tokens")
    out["test1_shape_types"] = test_shape(D, preds, n_iter, seed + 2, "types")
    out["test2_sharing"] = test_sharing(D, n_iter, seed + 3, shape_pred, pool_kinds)
    if full:
        out["test3_in_text"] = test_in_text(D, min(n_iter, 500), seed + 4)
        out["test4_pairs"] = test_pairs(D, n_iter, seed + 5)
        out["test5_zodiac_alignment"] = test_zodiac_align(D, n_iter, seed + 6, zod_prefix)
    return out


def headline(core):
    h = {}
    s = core["test1_shape_tokens"].get("all", {}).get("shape", {})
    h["shape_all_z"] = {k: v["z"] for k, v in s.items()}
    h["length_all_z"] = {k: v["z"] for k, v in core["test1_shape_tokens"].get("all", {}).get("length", {}).items()}
    for pn, pv in core["test2_sharing"].items():
        if isinstance(pv, dict) and "pairs" in pv:
            h["share_" + pn] = {k: (v["obs"], round(v["null_mean"], 2), v["z"]) for k, v in pv["pairs"].items()}
    if "test3_in_text" in core:
        h["in_text_tokens_paired_z"] = {k: v.get("paired_z") for k, v in core["test3_in_text"]["tokens"].items() if isinstance(v, dict)}
    if "test4_pairs" in core:
        h["pairs"] = {n: (core["test4_pairs"][n]["observed"], core["test4_pairs"][n]["pairs_ge2"]["null_mean"], core["test4_pairs"][n]["pairs_ge2"]["z"],
                          core["test4_pairs"][n]["pairs_ge3"]["null_mean"], core["test4_pairs"][n]["null_P_any_pair_ge3"])
                      for n in ("shuffle_all", "shuffle_within_section")}
    if "test5_zodiac_alignment" in core and "panel_index" in core["test5_zodiac_alignment"]:
        h["zodiac_align_z"] = {g: core["test5_zodiac_alignment"][g]["eq_index"]["z"] for g in ("panel_index", "ring_index")}
    return h


def main():
    res = {"meta": {"n_iter": N_ITER, "source_main": "ZL3b-n.txt", "crosscheck": "RF1b-e.txt",
                    "notes": "uncertain (?) words excluded; [a:b] reading 1 (sensitivity: reading 2); '.' and ',' split words; '<->' is a word break; "
                             "@NNN; rare glyphs are kept as single opaque units; in label lines <-> joins the halves of one label"}}
    shape_voy = lambda w: w.startswith("o") and "qo" not in w  # noqa: E731
    zl = parse(SRC / "ZL3b-n.txt")
    res["parse_counts"] = {"records": len(zl), "by_kind": dict(collections.Counter(r["kind"] for r in zl)),
                           "L_by_sub": dict(collections.Counter(r["sub"] for r in zl if r["kind"] == "L")),
                           "L_by_section_incl_unc": dict(collections.Counter(r["sec"] for r in zl if r["kind"] == "L"))}
    print("ZL main", flush=True)
    res["zl_main"] = run_core(zl, VOY_PRED, shape_voy, N_ITER, 1800)
    print("ZL zodiac sens (P+C+R pool)", flush=True)
    res["zl_main_pool_PCR"] = {"test1_shape_tokens": run_core_t1(Data(zl, ("P", "C", "R")), N_ITER, 1810)}
    print("ZL alt reading", flush=True)
    res["zl_alt_reading"] = run_core(parse(SRC / "ZL3b-n.txt", alt=True), VOY_PRED, shape_voy, N_ITER, 1820)
    print("RF", flush=True)
    res["rf_crosscheck"] = run_core(parse(SRC / "RF1b-e.txt"), VOY_PRED, shape_voy, N_ITER, 1830)
    print("synthetic", flush=True)
    sp = {"ends_us": lambda w: w.endswith("us"), "starts_a": lambda w: w.startswith("a"), "starts_c": lambda w: w.startswith("c"),
          "starts_p": lambda w: w.startswith("p")}
    res["synthetic_positive"] = run_core(build_synth(True, 7), sp, lambda w: w.endswith("us"), N_ITER, 1840)
    res["synthetic_negative"] = run_core(build_synth(False, 8), sp, None, N_ITER, 1850, pool_kinds=("b", "c"))
    print("negative multiseed", flush=True)
    ms = []
    for sd in range(100, 112):
        c = run_core(build_synth(False, sd), sp, None, 300, 1900 + sd, pool_kinds=("b", "c"))
        t5 = c["test5_zodiac_alignment"]
        ms.append({"seed": sd, "shape_ends_us_z": c["test1_shape_tokens"]["all"]["shape"]["ends_us"]["z"],
                   "length_mean_z": c["test1_shape_tokens"]["all"]["length"]["mean_len"]["z"],
                   "length_tv_z": c["test1_shape_tokens"]["all"]["length"]["tv_to_para"]["z"],
                   "share_bio_pharma_z_b": c["test2_sharing"]["b_whole_vocab_freq"]["pairs"]["biological|pharmaceutical"]["z"],
                   "share_bio_pharma_z_c": c["test2_sharing"]["c_label_section_permutation"]["pairs"]["biological|pharmaceutical"]["z"],
                   "in_text_exact_paired_z": c["test3_in_text"]["tokens"]["exact_in_other_half"]["paired_z"],
                   "pairs_ge2_z_within": c["test4_pairs"]["shuffle_within_section"]["pairs_ge2"]["z"],
                   "pairs_ge3_z_within": c["test4_pairs"]["shuffle_within_section"]["pairs_ge3"]["z"],
                   "zodiac_eq_index_z": t5.get("panel_index", {}).get("eq_index", {}).get("z")})
    res["synthetic_negative_multiseed"] = {"runs": ms, "summary": {
        k: {"mean_z": float(np.nanmean([m[k] for m in ms if m[k] is not None])),
            "sd_z": float(np.nanstd([m[k] for m in ms if m[k] is not None])),
            "frac_abs_z_gt_2": float(np.mean([abs(m[k]) > 2 for m in ms if m[k] is not None]))}
        for k in ms[0] if k != "seed"}}
    planted = [("p0r", "p1r"), ("p2r", "p3r"), ("p4r", "p5r"), ("p6r", "p7r")]
    pp = res["synthetic_positive"]["test4_pairs"]["shuffle_within_section"]["pairs"]
    res["synthetic_positive"]["planted_pair_check"] = [
        next(({"pair": p, "n_shared": x["n_shared"], "p_pair_specific": x["p_pair_specific"]} for x in pp if (x["a"], x["b"]) == p),
             {"pair": p, "n_shared": 0}) for p in planted]
    res["headline"] = {k: headline(res[k]) for k in ("zl_main", "zl_alt_reading", "rf_crosscheck", "synthetic_positive", "synthetic_negative")}
    OUT.parent.mkdir(exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(res["headline"], indent=1, default=str))


def run_core_t1(D, n_iter, seed):
    return test_shape(D, VOY_PRED, n_iter, seed, "tokens")


if __name__ == "__main__":
    main()
