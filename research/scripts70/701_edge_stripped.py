#!/usr/bin/env python3
"""Round 70 (prereg scripts70/PREREG70_EDGE_STRIPPED.md, issue #288).

Library: break pairs and within-line junctions, the stripping transforms (S0, Sa, Sb, Sb2, Sc, Sd),
measures G (last unit -> first unit MI), P (penultimate -> second unit MI) and W (leave-page-out
attested word pair share), the within-page permutation null, the matched within-line reference,
the section-stratified FIT/EVAL split, synthetic edge rules for prose (calibrated on Voynich FIT),
and the closed-line generators.

Run as a script: Voynich full corpus, EVAL half, section x Currier cells, and natural prose (C1),
each with the matched within-line reference -> results70/voynich.json, results70/prose_natural.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, time, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts53", "scripts51"):
    sys.path.insert(0, str(BASE / sub))
import common53 as K53  # noqa: E402
K = K53.K
L = K53.L
C47 = K53.C47
RES = BASE / "results70"
RES.mkdir(exist_ok=True)

OPS = ["S0", "Sa", "Sb", "Sb2", "Sc", "Sd"]
STRIP_OPS = ["Sa", "Sb", "Sb2", "Sc", "Sd"]
MEASURES = ["G", "P", "W"]
PFX_V = {"s", "d", "t", "o", "sh"}
MRK_V = {"m", "g"}
PFX_P_LIST = ["s", "d", "t", "o", "h"]
PFX_P = set(PFX_P_LIST)
MRK_P = {"M", "G"}
N_PERM_MAIN = 2000
N_PERM_REF = 500
N_REF = 10
MIN_CELL = 150
MAIN_PROSE = ["latin_bede", "italian_dante", "herbarium_de", "pittura_it", "pliny_la"]
ALL_PROSE = MAIN_PROSE + ["coloquios_pt"]
N_VOY_BREAKS = 3283


# ------------------------------------------------------------------ stats
def mi_int(x, y, nx, ny):
    c = np.bincount(x * ny + y, minlength=nx * ny).astype(float)
    n = c.sum()
    if n == 0:
        return 0.0
    c = c.reshape(nx, ny) / n
    px = c.sum(1, keepdims=True)
    py = c.sum(0, keepdims=True)
    nz = c > 0
    return float((c[nz] * np.log2(c[nz] / (px @ py)[nz])).sum())


def holm(ps):
    """ps: dict name -> p. Returns dict name -> Holm-adjusted p."""
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for r, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - r)))
        out[k] = run
    return out


def phi_upper(z):
    return 0.5 * math.erfc(z / math.sqrt(2)) if np.isfinite(z) else 1.0


# ------------------------------------------------------------------ structure
def has_at(u):
    return any(x.startswith("@") for x in u)


def line_list(tokens):
    """Lines as dicts: idx, pg, par, pi, words (tuples of units), cell."""
    out = []
    for idx in L.groups(tokens, "ln"):
        t0, tl = tokens[idx[0]], tokens[idx[-1]]
        out.append({"idx": idx, "pg": t0["pg"], "par": t0.get("par"), "pi": bool(t0.get("pi")),
                    "lt": t0.get("lt", "paragraph"), "words": [tuple(tokens[i]["u"]) for i in idx],
                    "cell": f"{tl.get('se')}|{tl.get('cu')}"})
    return out


def break_records(tokens):
    """(prev_words, next_words, page, cell) for each round-51 break."""
    lines = line_list(tokens)
    start = {ln["idx"][0]: k for k, ln in enumerate(lines)}
    out = []
    for a, b in K.breaks(tokens):
        k = start[b]
        prev, nxt = lines[k - 1], lines[k]
        assert prev["idx"][-1] == a
        out.append((prev["words"], nxt["words"], prev["pg"], prev["cell"]))
    return out


def junction_records(tokens):
    """(prev_part, next_part, page, cell) for every within-line junction of paragraph lines."""
    out = []
    for ln in line_list(tokens):
        if ln["lt"] != "paragraph":
            continue
        w = ln["words"]
        for k in range(1, len(w)):
            out.append((w[:k], w[k:], ln["pg"], ln["cell"]))
    return out


def transform(op, prev, nxt, pfx, mrk):
    if op == "Sd":
        if len(prev) < 2 or len(nxt) < 2:
            return None
        A, B = prev[-2], nxt[1]
    else:
        A, B = prev[-1], nxt[0]
        if op in ("Sb", "Sc") and len(A) >= 2 and A[-1] in mrk:
            A = A[:-1]
        if op == "Sb2" and A and A[-1] in mrk:
            if len(prev) < 2:
                return None
            A = prev[-2]
        if op in ("Sa", "Sc") and len(B) >= 2 and B[0] in pfx:
            B = B[1:]
    if not A or not B or has_at(A) or has_at(B):
        return None
    return A, B


def apply_op(records, op, pfx, mrk):
    out = []
    for prev, nxt, pg, cell in records:
        r = transform(op, prev, nxt, pfx, mrk)
        if r is not None:
            out.append((r[0], r[1], pg, cell))
    return out


def attested_table(junc_pairs):
    """Counter of (A, B) overall and per page, for leave-page-out attestation."""
    tot = collections.Counter()
    per = collections.defaultdict(collections.Counter)
    for A, B, pg, _ in junc_pairs:
        tot[(A, B)] += 1
        per[pg][(A, B)] += 1
    return tot, per


class PairTest:
    """Pairs sorted by page; one perm loop computes G, P, W."""

    def __init__(self, pairs, att):
        pairs = sorted(pairs, key=lambda r: r[2])
        self.n = len(pairs)
        pg = [r[2] for r in pairs]
        self.pairs = pairs
        codes = {}
        self.pgc = np.array([codes.setdefault(p, len(codes)) for p in pg])
        def enc(vals):
            d = {}
            arr = np.array([d.setdefault(v, len(d)) for v in vals], dtype=np.int64)
            return arr, max(1, len(d))
        self.gx, self.ngx = enc([r[0][-1] for r in pairs])
        self.gy, self.ngy = enc([r[1][0] for r in pairs])
        self.px, self.npx = enc([r[0][-2] if len(r[0]) > 1 else "_" for r in pairs])
        self.py, self.npy = enc([r[1][1] if len(r[1]) > 1 else "_" for r in pairs])
        # W: per-page blocks of attested matrix
        tot, per = att
        flat, rowbase, colshift = [], np.zeros(self.n, dtype=np.int64), np.zeros(self.n, dtype=np.int64)
        off = 0
        s = 0
        while s < self.n:
            e = s
            while e < self.n and pg[e] == pg[s]:
                e += 1
            k = e - s
            own = per.get(pg[s], {})
            for i in range(s, e):
                Ai = pairs[i][0]
                for j in range(s, e):
                    key = (Ai, pairs[j][1])
                    flat.append(1.0 if tot.get(key, 0) - own.get(key, 0) >= 1 else 0.0)
                rowbase[i] = off + (i - s) * k
                colshift[i] = i - s
            off += k * k
            s = e
        self.flat = np.array(flat)
        self.rowbase, self.colshift = rowbase, colshift
        self.ident = np.arange(self.n)

    def stats(self, order):
        g = mi_int(self.gx, self.gy[order], self.ngx, self.ngy)
        p = mi_int(self.px, self.py[order], self.npx, self.npy)
        w = float(self.flat[self.rowbase + self.colshift[order]].mean()) if self.n else float("nan")
        return g, p, w

    def run(self, n_perm, seed, gaussian_p=False):
        if self.n < 30:
            return {m: {"n": self.n} for m in MEASURES}
        obs = self.stats(self.ident)
        rng = np.random.default_rng(seed)
        null = np.empty((n_perm, 3))
        for t in range(n_perm):
            order = np.lexsort((rng.random(self.n), self.pgc))
            null[t] = self.stats(order)
        out = {}
        for k, m in enumerate(MEASURES):
            nv = null[:, k]
            mu, sd = float(nv.mean()), float(nv.std(ddof=1))
            z = (obs[k] - mu) / sd if sd > 0 else float("nan")
            p = phi_upper(z) if gaussian_p else float((1 + np.sum(nv >= obs[k] - 1e-12)) / (n_perm + 1))
            out[m] = {"n": self.n, "obs": float(obs[k]), "null_mean": mu, "null_sd": sd, "z": float(z),
                      "ratio": float(obs[k] / mu) if mu else float("nan"), "p": p}
        return out


def edge_sets(kind):
    return (PFX_V, MRK_V) if kind == "voynich" else (PFX_P, MRK_P)


def run_corpus(tokens, kind, n_perm=N_PERM_MAIN, seed=7001, ref=True, cells=False, gaussian_p=False,
               ops=OPS, page_filter=None):
    """All ops x measures on breaks (+ matched within-line reference, + per-cell)."""
    pfx, mrk = edge_sets(kind)
    brk = break_records(tokens)
    jun = junction_records(tokens)
    if page_filter is not None:
        brk = [r for r in brk if r[2] in page_filter]
    res = {"n_breaks": len(brk), "ops": {}}
    for op in ops:
        bp = apply_op(brk, op, pfx, mrk)
        jp_all = apply_op(jun, op, pfx, mrk)
        att = attested_table(jp_all)
        row = {"break": PairTest(bp, att).run(n_perm, seed, gaussian_p)}
        if ref:
            need = collections.Counter(r[2] for r in bp)
            if page_filter is not None:
                jp = [r for r in jp_all if r[2] in page_filter]
            else:
                jp = jp_all
            bypg = collections.defaultdict(list)
            for r in jp:
                bypg[r[2]].append(r)
            zs = {m: [] for m in MEASURES}
            for d in range(N_REF):
                rng = np.random.default_rng(7010 + d)
                samp = []
                for pg, k in need.items():
                    c = bypg.get(pg, [])
                    if not c:
                        continue
                    sel = rng.choice(len(c), min(k, len(c)), replace=False)
                    samp += [c[i] for i in sel]
                rr = PairTest(samp, att).run(N_PERM_REF, 7020 + d)
                for m in MEASURES:
                    zs[m].append(rr[m].get("z", float("nan")))
            row["within_ref"] = {m: {"z_mean": float(np.nanmean(zs[m])), "z_sd": float(np.nanstd(zs[m])),
                                     "z_all": zs[m]} for m in MEASURES}
        if cells:
            row["cells"] = {}
            cc = collections.Counter(r[3] for r in bp)
            for cell, n in sorted(cc.items()):
                sub = [r for r in bp if r[3] == cell]
                row["cells"][cell] = (PairTest(sub, att).run(n_perm, seed, gaussian_p) if n >= MIN_CELL
                                      else {"n": n, "tested": False})
        res["ops"][op] = row
    fam = {f"{op}.{m}": res["ops"][op]["break"][m]["p"] for op in STRIP_OPS for m in MEASURES
           if "p" in res["ops"][op]["break"][m]}
    res["holm"] = holm(fam)
    return res


# ------------------------------------------------------------------ split
def cell_of_page(tokens):
    c = collections.defaultdict(collections.Counter)
    order = []
    for t in tokens:
        if t["pg"] not in c:
            order.append(t["pg"])
        c[t["pg"]][f"{t.get('se')}|{t.get('cu')}"] += 1
    return {p: c[p].most_common(1)[0][0] for p in order}, order


def fit_eval_pages(tokens):
    cp, order = cell_of_page(tokens)
    k = collections.Counter()
    fit, ev = set(), set()
    for p in order:
        (fit if k[cp[p]] % 2 == 0 else ev).add(p)
        k[cp[p]] += 1
    return fit, ev


# ------------------------------------------------------------------ calibration and edge rules
def tv(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    na, nb = sum(ca.values()), sum(cb.values())
    return 0.5 * sum(abs(ca[u] / na - cb[u] / nb) for u in set(ca) | set(cb))


def calibrate(voy):
    fit, _ = fit_eval_pages(voy)
    t = [x for x in voy if x["pg"] in fit]
    el = K.eligible_lines(t)
    first = [t[idx[0]]["u"] for idx in el]
    mid = [t[i]["u"] for idx in el for i in idx[1:-1]]
    r_ls = tv([u[0] for u in first], [u[0] for u in mid])
    pw = collections.Counter(u[0] for u in first if len(u) >= 2 and u[0] in PFX_V)
    vmap = {"s": "s", "d": "d", "t": "t", "o": "o", "sh": "h"}
    pfx_w = {vmap[k]: pw[k] / sum(pw.values()) for k in PFX_V}
    rows = [r for r in C47.line_table(t) if r["eligible"]]
    lastf = [t[r["idx"][-1]]["u"][-1] for r in rows]
    lastm = [t[i]["u"][-1] for r in rows for i in r["idx"][1:-1]]
    r_le = tv(lastf, lastm)
    m_n, g_n = lastf.count("m"), lastf.count("g")
    y6 = K53.y_alt(K.with_par(t), 1)
    return {"fit_pages": len(fit), "r_ls": r_ls, "pfx_w": pfx_w, "r_le": r_le,
            "marker_w": {"M": m_n / (m_n + g_n), "G": g_n / (m_n + g_n)}, "y6_fit": y6,
            "a_alt": max(0.0, 1.0 - y6)}


def apply_edge_rules(tokens, cal, seed):
    """Synthetic Voynich-like edge rules on a prose token list (units = letters)."""
    rng = random.Random(seed)
    out = [dict(t, u=list(t["u"])) for t in tokens]
    pl = list(cal["pfx_w"].keys())
    pw = [cal["pfx_w"][k] for k in pl]
    ml = list(cal["marker_w"].keys())
    mw = [cal["marker_w"][k] for k in ml]
    prev_first, prev_par = None, None
    for idx in L.groups(out, "ln"):
        t0, tl = out[idx[0]], out[idx[-1]]
        if not t0.get("pi") and rng.random() < cal["r_ls"]:
            c = rng.choices(pl, weights=pw)[0]
            if rng.random() < 0.5 or len(t0["u"]) < 2:
                t0["u"] = [c] + t0["u"]
            else:
                t0["u"] = [c] + t0["u"][1:]
        if (not t0.get("pi") and prev_par == t0.get("par") and prev_first is not None
                and t0["u"][0] == prev_first and rng.random() < cal["a_alt"]):
            c = rng.choices([x for x in pl if x != prev_first],
                            weights=[w for x, w in zip(pl, pw) if x != prev_first])[0]
            t0["u"] = [c] + t0["u"]
        if rng.random() < cal["r_le"]:
            mk = rng.choices(ml, weights=mw)[0]
            if rng.random() < 0.5 or len(tl["u"]) < 2:
                tl["u"] = tl["u"] + [mk]
            else:
                tl["u"] = tl["u"][:-1] + [mk]
        for i in (idx[0], idx[-1]):
            out[i]["w"] = "".join(out[i]["u"])
        prev_first, prev_par = t0["u"][0], t0.get("par")
    return out


def closed_lines(tokens, seed):
    """Non-first lines of each paragraph put in random order (words and within-line order kept)."""
    rng = random.Random(seed)
    lines = L.groups(tokens, "ln")
    out, k = [], 0
    while k < len(lines):
        par = tokens[lines[k][0]].get("par")
        pg = tokens[lines[k][0]]["pg"]
        j = k
        while j < len(lines) and tokens[lines[j][0]].get("par") == par and tokens[lines[j][0]]["pg"] == pg:
            j += 1
        block = lines[k:j]
        rest = block[1:]
        rng.shuffle(rest)
        for idx in [block[0]] + rest:
            out += [dict(tokens[i], u=list(tokens[i]["u"])) for i in idx]
        k = j
    return out


def closed_prose(tokens, seed):
    """Each line refilled with a contiguous run of the corpus' own running words from a random offset."""
    rng = random.Random(seed)
    stream = [list(t["u"]) for t in tokens]
    n = len(stream)
    out = [dict(t, u=list(t["u"])) for t in tokens]
    for idx in L.groups(out, "ln"):
        o = rng.randrange(n)
        for j, i in enumerate(idx):
            out[i]["u"] = list(stream[(o + j) % n])
            out[i]["w"] = "".join(out[i]["u"])
    return out


def prose(name):
    """Prose control token list (Pliny truncated to the first pages giving >= 3,283 breaks)."""
    t = K.control(name)
    if name == "pliny_la":
        cnt = collections.Counter(t[a]["pg"] for a, _ in K.breaks(t))
        pages, keep, run = [], set(), 0
        for x in t:
            if x["pg"] not in keep and run < N_VOY_BREAKS:
                keep.add(x["pg"])
                run += cnt.get(x["pg"], 0)
        t = K._finish([dict(x) for x in t if x["pg"] in keep])
    return t


def jdump(obj, path):
    K.jdump(obj, path)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    voy = K.with_par(K.voynich())
    fit, ev = fit_eval_pages(voy)
    out = {"n_tokens": len(voy), "fit_pages": len(fit), "eval_pages": len(ev)}
    out["full"] = run_corpus(voy, "voynich", cells=True)
    print("full done", round(time.time() - t0), flush=True)
    out["eval"] = run_corpus(voy, "voynich", page_filter=ev)
    out["fit"] = run_corpus(voy, "voynich", page_filter=fit, ref=False)
    print("halves done", round(time.time() - t0), flush=True)
    # Holm over all tested cells x 15
    fam = {}
    for op in STRIP_OPS:
        for cell, r in out["full"]["ops"][op]["cells"].items():
            for m in MEASURES:
                if isinstance(r.get(m), dict) and "p" in r[m]:
                    fam[f"{cell}.{op}.{m}"] = r[m]["p"]
    out["cells_holm"] = holm(fam)
    # EVAL z per cell for the record
    out["eval_cells"] = {}
    evc = run_corpus(voy, "voynich", page_filter=ev, ref=False, cells=True, ops=STRIP_OPS)
    for op in STRIP_OPS:
        out["eval_cells"][op] = {c: {m: r[m].get("z") for m in MEASURES if isinstance(r.get(m), dict)}
                                 for c, r in evc["ops"][op]["cells"].items()}
    jdump(out, RES / "voynich.json")
    print("voynich written", round(time.time() - t0), flush=True)
    nat = {}
    for name in ALL_PROSE:
        tok = prose(name)
        nat[name] = run_corpus(tok, "prose")
        print(name, nat[name]["n_breaks"], round(time.time() - t0), flush=True)
    jdump(nat, RES / "prose_natural.json")


if __name__ == "__main__":
    main()
