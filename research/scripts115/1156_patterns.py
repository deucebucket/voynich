#!/usr/bin/env python3
"""Round 115 step 7: the strongest usage patterns per symbol (descriptive; no meanings), with nulls and controls.

For every glyph with n >= 100 in corpus 10b (glyph alphabet), and for each table (word position, line position,
line-initial / line-final, paragraph position, section, hand), the cell with the largest enrichment
obs / exp, where exp comes from the all-glyph base.  Significance is against the own-shuffle null: glyph
identities permuted within each page over the same glyph slots (30 seeds; mean, sd, z, ratio).
Controls under identical processing: Bede's Latin (letters as glyphs; positive control: Latin word-final
letters such as m / s must come out end-enriched with large z) and Dante (corpus 10b carries no generated corpus).
Compare-two (A4): total-variation distance between two symbols' tables vs a label-permutation null over their
pooled occurrences (200 permutations); positive control a vs o, null control two random halves of o.
Output: results115/usage_patterns.json
"""
import collections
import json
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402
import lib10  # noqa: E402

SEEDS = 30


def slots_of(lines):
    """lines: [(page, para_pos, hand, section, [[glyph]])] -> parallel arrays over glyph slots."""
    G, page, wp, lp, li, lf, pp, hd, se = [], [], [], [], [], [], [], [], []
    for (pg, ppos, h, s, words) in lines:
        n = len(words)
        for wi, w in enumerate(words):
            lpb = (0 if wi == 0 else 6 if wi == n - 1 else 1 if wi == 1 else 5 if wi == n - 2 else
                   2 if wi == 2 else 4 if wi == n - 3 else 3)
            for j, g in enumerate(w):
                G.append(g); page.append(pg)
                wp.append(0 if len(w) == 1 else 1 if j == 0 else 3 if j == len(w) - 1 else 2)
                lp.append(lpb); li.append(wi == 0 and j == 0); lf.append(wi == n - 1 and j == len(w) - 1)
                pp.append(ppos); hd.append(h); se.append(s)
    return dict(G=np.array(G, object), page=np.array(page, object), wp=np.array(wp), lp=np.array(lp),
                li=np.array(li), lf=np.array(lf), pp=np.array(pp), hd=np.array(hd, object), se=np.array(se, object))


TABLES = {"word_pos": ("wp", ["alone", "start", "middle", "end"]),
          "line_pos": ("lp", ["first", "2nd", "3rd", "middle", "3rd-last", "2nd-last", "last"]),
          "line_initial": ("li", [False, True]), "line_final": ("lf", [False, True]),
          "para": ("pp", [0, 1, 2]), "hand": ("hd", None), "section": ("se", None)}
PARA_NAMES = {0: "first line", 1: "body", 2: "last line"}


def cell_counts(S, G, glyph, col, cats):
    m = G == glyph
    v = S[col][m]
    return np.array([(v == c).sum() for c in cats], float)


def patterns(S, glyphs, rng, seeds=SEEDS):
    perms = []
    pages = S["page"]
    idx_by_page = collections.defaultdict(list)
    for i, p in enumerate(pages):
        idx_by_page[p].append(i)
    for s in range(seeds):
        r = np.random.default_rng(1000 + s)
        Gp = S["G"].copy()
        for p, ix in idx_by_page.items():
            ix = np.array(ix)
            Gp[ix] = Gp[r.permutation(ix)]
        perms.append(Gp)
    out = {}
    for g in glyphs:
        n = int((S["G"] == g).sum())
        res = []
        for tname, (col, cats) in TABLES.items():
            cats = cats if cats is not None else sorted(set(S[col]))
            catvals = list(range(len(cats))) if tname in ("word_pos", "line_pos") else cats
            if tname == "para":
                valid = S["pp"] >= 0
            else:
                valid = np.ones(len(S["G"]), bool)
            base = np.array([((S[col] == c) & valid).sum() for c in catvals], float)
            obs = cell_counts({k: v[valid] for k, v in S.items()}, S["G"][valid], g, col, catvals)
            if obs.sum() == 0:
                continue
            exp = base / base.sum() * obs.sum()
            nulls = np.array([cell_counts({k: v[valid] for k, v in S.items()}, Gp[valid], g, col, catvals) for Gp in perms])
            mu, sd = nulls.mean(0), nulls.std(0) + 1e-9
            z = (obs - mu) / sd
            for ci, c in enumerate(cats):
                if tname in ("line_initial", "line_final") and c is False:
                    continue
                if exp[ci] < 5:
                    continue
                name = PARA_NAMES.get(c, c) if tname == "para" else c
                res.append(dict(table=tname, cell=str(name), obs=int(obs[ci]), exp=round(float(exp[ci]), 1),
                                ratio=round(float(obs[ci] / exp[ci]), 3), null_mean=round(float(mu[ci]), 1),
                                null_sd=round(float(sd[ci]), 2), z=round(float(z[ci]), 1)))
        res.sort(key=lambda x: -abs(x["z"]))
        out[g] = dict(n=n, top=res[:8])
    return out


def tv_null(A, B, rng, n_perm=200):
    """A, B: arrays of category values of two symbols' occurrences; TV distance and permutation null."""
    cats = sorted(set(A) | set(B))

    def tv(a, b):
        pa = np.array([(a == c).mean() for c in cats]); pb = np.array([(b == c).mean() for c in cats])
        return 0.5 * np.abs(pa - pb).sum()
    obs = tv(A, B)
    pool = np.concatenate([A, B])
    nulls = []
    for _ in range(n_perm):
        p = rng.permutation(pool)
        nulls.append(tv(p[:len(A)], p[len(A):]))
    mu, sd = float(np.mean(nulls)), float(np.std(nulls)) + 1e-12
    return dict(tv=round(obs, 4), null_mean=round(mu, 4), null_sd=round(sd, 4), z=round((obs - mu) / sd, 1),
                ratio=round(obs / mu, 2) if mu else None, n_perm=n_perm)


def corpus_lines(name):
    toks = lib10.load_corpus(name, version="10b")
    lines = []
    cur = None
    par_lines = collections.defaultdict(list)
    for t in toks:
        if cur is None or cur[0] != t["ln"]:
            cur = [t["ln"], t["pg"], t.get("par"), t.get("lt"), str(t.get("hd") or "?"), str(t.get("se") or "?"), []]
            lines.append(cur)
        u = L.atomic(t["u"]) if name.startswith("voynich") else list(t["w"])
        cur[6].append(u)
    for i, ln in enumerate(lines):
        if ln[3] == "paragraph" and ln[2]:
            par_lines[ln[2]].append(i)
    pp = {}
    for idx in par_lines.values():
        for q, i in enumerate(idx):
            pp[i] = 0 if q == 0 else 2 if q == len(idx) - 1 else 1
    return [(ln[1], pp.get(i, -1), ln[4], ln[5], ln[6]) for i, ln in enumerate(lines) if ln[6]]


def main():
    rng = np.random.default_rng(L.SEED)
    out = {}
    V = slots_of(corpus_lines("voynich_all"))
    cnt = collections.Counter(V["G"])
    common = [g for g, n in cnt.most_common() if n >= 100]
    out["voynich"] = patterns(V, common, rng)
    L.log("1156_patterns", f"voynich done ({len(common)} glyphs)")
    for ctrl in ("latin_bede", "italian_dante"):
        try:
            C = slots_of(corpus_lines(ctrl))
        except KeyError:
            continue
        cc = collections.Counter(C["G"])
        out[ctrl] = patterns(C, [g for g, n in cc.most_common(12)], rng, seeds=SEEDS)
        L.log("1156_patterns", f"{ctrl} done")
    # A4 compare-two controls
    cmp = {}
    o_idx = np.flatnonzero(V["G"] == "o")
    half = rng.permutation(o_idx)
    for col in ("wp", "lp", "pp"):
        cmp[f"a_vs_o:{col}"] = tv_null(V[col][V["G"] == "a"], V[col][V["G"] == "o"], rng)
        cmp[f"o_half_vs_half:{col}"] = tv_null(V[col][half[:len(half) // 2]], V[col][half[len(half) // 2:]], rng)
    out["compare_controls"] = cmp
    L.dump(L.RES / "usage_patterns.json", out, indent=1)
    L.log("1156_patterns", "DONE")


if __name__ == "__main__":
    main()
