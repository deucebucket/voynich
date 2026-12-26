#!/usr/bin/env python3
"""Round 86 shared code (prereg scripts86/PREREG86_GAP_CLOSURE.md, issue #325).

Is the closure of K42 tied to the written line, or to any interruption of the writing?
Junction types inside Voynich paragraph lines: drawing gaps (ZL3b '<->' / '<->'-like '<~>'),
ordinary within-line junctions, and line breaks (round 51 definition).

Contents
  gap_map()            line id -> set of junction positions k (gap after the k-th running word)
  junctions()          all within-line junctions with labels, and round-51 breaks, as pair records
  Engine               G / P / W under a within-group permutation null, on any subset of records
  matched sets         equal-n within-line and break references, matched on page and position
  dtest()              matched-pair label-swap test of 'gap coupling weaker than within-line'
  edge tests           line-start (first unit) and line-end (last unit) log-likelihood scores
  layout + generators  prose or Voynich words laid on the Voynich layout as line or segment composers
  classify()           the preregistered six-way reading of one corpus
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import re, sys, math, json, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts10", "scripts51", "scripts78"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L          # noqa: E402
import common51 as K       # noqa: E402

RES = BASE / "results86"
RES.mkdir(exist_ok=True)
ZL = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"
MEASURES = ["G", "P", "W"]
# round-70 edge-rule calibration (results70/verdict.json, Voynich FIT half)
CAL70 = {"r_ls": 0.399, "pfx_w": {"d": 0.30, "o": 0.30, "s": 0.20, "h": 0.11, "t": 0.09},
         "r_le": 0.227, "marker_w": {"M": 0.86, "G": 0.14}, "a_alt": 0.44}


# ------------------------------------------------------------------ stats helpers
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
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for r, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - r)))
        out[k] = run
    return out


def phi_upper(z):
    return 0.5 * math.erfc(z / math.sqrt(2)) if np.isfinite(z) else 1.0


def has_at(u):
    return any(x.startswith("@") for x in u)


def jdump(obj, path):
    K.jdump(obj, path)


# ------------------------------------------------------------------ drawing gaps from ZL3b
def _clean_zl(s):
    s = re.sub(r"<!.*?>", "", s)
    s = s.replace("<->", "|").replace("<~>", "|")
    s = re.sub(r"<[^>]*>", "", s)
    s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s)
    return re.sub(r"[{}]", "", s)


def gap_map_raw():
    """line id -> sorted list of eva word indices k (1-based) after which a drawing gap lies.
    Only lines whose ZL word count equals the eva_words line count are kept."""
    ev = collections.Counter()
    for l in open(BASE / "data" / "eva_words.jsonl"):
        r = json.loads(l)
        ev[r["line_id"]] += 1
    out, stats = {}, collections.Counter()
    for row in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"<(f[^.>]+)\.(\d+),([^>]*)>\s*(.*)", row)
        if not m or ("<->" not in m.group(4) and "<~>" not in m.group(4)):
            continue
        lid = f"{m.group(1)}:{m.group(2)}"
        stats["zl_lines"] += 1
        stats["zl_dash"] += m.group(4).count("<->")
        stats["zl_tilde"] += m.group(4).count("<~>")
        segs = _clean_zl(m.group(4)).split("|")
        cnt = [len([w for w in re.split(r"[.,]", g) if w.strip()]) for g in segs]
        if sum(cnt) != ev.get(lid, -1):
            stats["lines_unaligned"] += 1
            continue
        ks, c = [], 0
        for x in cnt[:-1]:
            c += x
            ks.append(c)
        out[lid] = ks
    return out, dict(stats)


def gap_map(tokens):
    """line id -> set of running-corpus junction positions k (gap between the k-th and (k+1)-th
    running word of the line, 1-based k).  A gap is kept only if both neighbouring eva words are
    in the running corpus and consecutive (no dropped word between them) and 1 <= k < n."""
    raw, stats = gap_map_raw()
    bylin = collections.defaultdict(list)
    for i, t in enumerate(tokens):
        bylin[t["ln"]].append(i)
    out = {}
    for lid, ks in raw.items():
        idx = bylin.get(lid)
        if not idx:
            stats["gaps_line_not_running"] = stats.get("gaps_line_not_running", 0) + len(ks)
            continue
        widx = [int(tokens[i]["wid"].rsplit(".", 1)[1]) for i in idx]
        for k in ks:
            if k in widx and (k + 1) in widx and widx.index(k + 1) == widx.index(k) + 1:
                pos = widx.index(k) + 1
                if 1 <= pos < len(idx):
                    out.setdefault(lid, set()).add(pos)
                    stats["gaps_mapped"] = stats.get("gaps_mapped", 0) + 1
                    continue
            stats["gaps_unmapped"] = stats.get("gaps_unmapped", 0) + 1
    return out, stats


# ------------------------------------------------------------------ records
def line_list(tokens):
    out = []
    for idx in L.groups(tokens, "ln"):
        t0, tl = tokens[idx[0]], tokens[idx[-1]]
        out.append({"idx": idx, "ln": t0["ln"], "pg": t0["pg"], "par": t0.get("par"), "pi": bool(t0.get("pi")),
                    "lt": t0.get("lt", "paragraph"), "words": [tuple(tokens[i]["u"]) for i in idx],
                    "cell": f"{tl.get('se')}|{tl.get('cu')}"})
    return out


def bucket(k, n):
    return (min(k, 4), min(n - k, 4))


def records(tokens, gaps):
    """Pair records (dicts) for every within-line junction and every round-51 break.
    type: 'gap' | 'wl' | 'brk'.  A: words before (tuple of unit tuples), B: words after.
    Junctions with an '@' unit in either adjacent word are dropped (round 51/70 rule)."""
    lines = line_list(tokens)
    start = {ln["idx"][0]: j for j, ln in enumerate(lines)}
    recs = []
    for j, ln in enumerate(lines):
        if ln["lt"] != "paragraph":
            continue
        w, n = ln["words"], len(ln["words"])
        g = gaps.get(ln["ln"], set())
        for k in range(1, n):
            if has_at(w[k - 1]) or has_at(w[k]):
                continue
            recs.append({"type": "gap" if k in g else "wl", "A": w[:k], "B": w[k:], "pg": ln["pg"],
                         "cell": ln["cell"], "ln": ln["ln"], "k": k, "n": n, "bk": bucket(k, n),
                         "gapline": bool(g), "first": w[0], "pi": ln["pi"]})
    for a, b in K.breaks(tokens):
        j = start[b]
        prev, nxt = lines[j - 1], lines[j]
        if has_at(prev["words"][-1]) or has_at(nxt["words"][0]):
            continue
        recs.append({"type": "brk", "A": prev["words"], "B": nxt["words"], "pg": prev["pg"],
                     "cell": prev["cell"], "ln": nxt["ln"], "k": len(prev["words"]), "n": None,
                     "bk": None, "gapline": False, "first": nxt["words"][0], "pi": False})
    return recs


# ------------------------------------------------------------------ engine
class Engine:
    """Global encoding of all records; G, P, W for any subset under a within-group permutation.
    W attestation: (A_last, B_first) occurs as an ordinary within-line pair ('wl') in another group."""

    def __init__(self, recs, group_of=None):
        self.recs = recs
        n = len(recs)
        self.n = n
        grp = [group_of[r["pg"]] if group_of else r["pg"] for r in recs]
        codes = {}
        self.g = np.array([codes.setdefault(x, len(codes)) for x in grp], dtype=np.int64)
        self.ngroups = len(codes)

        def enc(vals):
            d = {}
            arr = np.array([d.setdefault(v, len(d)) for v in vals], dtype=np.int64)
            return arr, max(1, len(d))
        self.gx, self.ngx = enc([r["A"][-1][-1] for r in recs])
        self.gy, self.ngy = enc([r["B"][0][0] for r in recs])
        self.px, self.npx = enc([r["A"][-1][-2] if len(r["A"][-1]) > 1 else "_" for r in recs])
        self.py, self.npy = enc([r["B"][0][1] if len(r["B"][0]) > 1 else "_" for r in recs])
        self.aw, _ = enc([r["A"][-1] for r in recs])
        self.bw, _ = enc([r["B"][0] for r in recs])
        tot = collections.Counter()
        per = collections.defaultdict(collections.Counter)
        for r, gg in zip(recs, self.g):
            if r["type"] == "wl":
                key = (r["A"][-1], r["B"][0])
                tot[key] += 1
                per[gg][key] += 1
        self.tot, self.per = tot, per
        self._att = {}

    def att(self, i, j):
        """attested(A_i, B_j) leaving out group of i (i and j share a group in all uses)."""
        key = (i, j)
        v = self._att.get(key)
        if v is None:
            k2 = (self.recs[i]["A"][-1], self.recs[j]["B"][0])
            v = 1.0 if self.tot.get(k2, 0) - self.per[self.g[i]].get(k2, 0) >= 1 else 0.0
            self._att[key] = v
        return v

    def prep(self, S):
        S = np.asarray(sorted(S, key=lambda i: self.g[i]), dtype=np.int64)
        gS = self.g[S]
        # per-subset dense attestation, block per group
        blocks, off, loc, k_of = [], np.zeros(len(S), dtype=np.int64), np.zeros(len(S), dtype=np.int64), {}
        flat = []
        o = 0
        s = 0
        while s < len(S):
            e = s
            while e < len(S) and gS[e] == gS[s]:
                e += 1
            k = e - s
            for a in range(s, e):
                for b in range(s, e):
                    flat.append(self.att(S[a], S[b]))
                off[a] = o + (a - s) * k
                loc[a] = a - s
            o += k * k
            s = e
        return {"S": S, "gS": gS, "flat": np.array(flat), "off": off, "loc": loc,
                "start": np.searchsorted(gS, gS)}

    def stats(self, P, order):
        """order: positions (0..len-1) giving the partner B for each A, within group."""
        S = P["S"]
        g = mi_int(self.gx[S], self.gy[S[order]], self.ngx, self.ngy)
        p = mi_int(self.px[S], self.py[S[order]], self.npx, self.npy)
        w = float(P["flat"][P["off"] + (order - P["start"])].mean()) if len(S) else float("nan")
        return np.array([g, p, w])

    def perm_order(self, P, rng):
        return np.lexsort((rng.random(len(P["S"])), P["gS"]))

    def test(self, S, n_perm, seed, gaussian_p=False):
        P = self.prep(S)
        m = len(P["S"])
        if m < 30:
            return {"n": m}
        ident = np.arange(m)
        obs = self.stats(P, ident)
        rng = np.random.default_rng(seed)
        null = np.array([self.stats(P, self.perm_order(P, rng)) for _ in range(n_perm)])
        out = {"n": m}
        for k, name in enumerate(MEASURES):
            nv = null[:, k]
            mu, sd = float(nv.mean()), float(nv.std(ddof=1))
            z = (obs[k] - mu) / sd if sd > 0 else float("nan")
            p = phi_upper(z) if gaussian_p else float((1 + np.sum(nv >= obs[k] - 1e-12)) / (n_perm + 1))
            out[name] = {"obs": float(obs[k]), "null_mean": mu, "null_sd": sd, "z": float(z),
                         "ratio": float(obs[k] / mu) if mu else float("nan"), "p": p}
        return out

    def excess(self, S, n_perm, rng):
        P = self.prep(S)
        obs = self.stats(P, np.arange(len(P["S"])))
        null = np.mean([self.stats(P, self.perm_order(P, rng)) for _ in range(n_perm)], axis=0)
        return obs - null


# ------------------------------------------------------------------ matched references
def match_wl(recs, gap_idx, seed, pool_filter=None):
    """One matched within-line junction per gap junction: same page and position bucket;
    fallback same page any bucket; fallback same cell same bucket.  Without replacement."""
    rng = random.Random(seed)
    by_pb, by_p, by_cb = (collections.defaultdict(list) for _ in range(3))
    for i, r in enumerate(recs):
        if r["type"] != "wl" or (pool_filter and not pool_filter(r)):
            continue
        by_pb[(r["pg"], r["bk"])].append(i)
        by_p[r["pg"]].append(i)
        by_cb[(r["cell"], r["bk"])].append(i)
    for d in (by_pb, by_p, by_cb):
        for v in d.values():
            rng.shuffle(v)
    used, out = set(), []
    for gi in gap_idx:
        r = recs[gi]
        pick = None
        for cand in (by_pb.get((r["pg"], r["bk"]), []), by_p.get(r["pg"], []), by_cb.get((r["cell"], r["bk"]), [])):
            for c in cand:
                if c not in used:
                    pick = c
                    break
            if pick is not None:
                break
        if pick is not None:
            used.add(pick)
        out.append(pick)
    return out


def match_brk(recs, gap_idx, seed):
    """One break per gap junction from the same page (fallback same cell), without replacement."""
    rng = random.Random(seed)
    by_p, by_c = collections.defaultdict(list), collections.defaultdict(list)
    for i, r in enumerate(recs):
        if r["type"] == "brk":
            by_p[r["pg"]].append(i)
            by_c[r["cell"]].append(i)
    for d in (by_p, by_c):
        for v in d.values():
            rng.shuffle(v)
    used, out = set(), []
    for gi in gap_idx:
        r = recs[gi]
        pick = None
        for cand in (by_p.get(r["pg"], []), by_c.get(r["cell"], [])):
            for c in cand:
                if c not in used:
                    pick = c
                    break
            if pick is not None:
                break
        if pick is not None:
            used.add(pick)
        out.append(pick)
    return out


def dtest(eng, pairs, n_swap, n_perm, seed):
    """pairs: list of (gap i, reference j).  d = excess(ref set) - excess(gap set) per measure;
    null: swap labels within each pair with prob 1/2.  One-sided p for 'gap weaker than reference'."""
    pairs = [(a, b) for a, b in pairs if b is not None]
    rng = np.random.default_rng(seed)
    a = np.array([p[0] for p in pairs])
    b = np.array([p[1] for p in pairs])
    d_obs = eng.excess(b, n_perm, rng) - eng.excess(a, n_perm, rng)
    null = []
    for _ in range(n_swap):
        sw = rng.random(len(a)) < 0.5
        A = np.where(sw, b, a)
        B = np.where(sw, a, b)
        null.append(eng.excess(B, n_perm, rng) - eng.excess(A, n_perm, rng))
    null = np.array(null)
    out = {"n_pairs": len(pairs)}
    for k, m in enumerate(MEASURES):
        nv = null[:, k]
        sd = float(nv.std(ddof=1))
        out[m] = {"d": float(d_obs[k]), "null_mean": float(nv.mean()), "null_sd": sd,
                  "z": float((d_obs[k] - nv.mean()) / sd) if sd > 0 else float("nan"),
                  "p": float((1 + np.sum(nv >= d_obs[k] - 1e-12)) / (n_swap + 1))}
    return out


# ------------------------------------------------------------------ edge tests
class EdgeModel:
    """Leave-page-out log-likelihood scores: line-start (first unit, line-first vs line-middle words)
    and line-end (last unit, line-last vs line-middle words).  Middle words exclude words next to a gap."""

    def __init__(self, tokens, gaps):
        self.lines = [l for l in line_list(tokens) if l["lt"] == "paragraph" and len(l["words"]) >= 2]
        I, F, M = (collections.defaultdict(collections.Counter) for _ in range(3))
        for l in self.lines:
            w, g = l["words"], gaps.get(l["ln"], set())
            adj = set()
            for k in g:
                adj |= {k - 1, k}       # 0-based indices of the words before / after the gap
            if not l["pi"] and not has_at(w[0]):
                I[l["pg"]][w[0][0]] += 1
            if not has_at(w[-1]):
                F[l["pg"]][w[-1][-1]] += 1
            for j in range(1, len(w) - 1):
                if j in adj or has_at(w[j]):
                    continue
                M[l["pg"]][("s", w[j][0])] += 1
                M[l["pg"]][("e", w[j][-1])] += 1
        self.I, self.F, self.M = I, F, M
        self.It, self.Ft, self.Mt = (sum(d.values(), collections.Counter()) for d in (I, F, M))
        self.units_s = set(self.It) | {u for (k, u) in self.Mt if k == "s"}
        self.units_e = set(self.Ft) | {u for (k, u) in self.Mt if k == "e"}
        self._cache = {}

    def score(self, kind, unit, pg):
        key = (kind, unit, pg)
        v = self._cache.get(key)
        if v is not None:
            return v
        if kind == "s":
            E, Et, V = self.I[pg], self.It, len(self.units_s)
        else:
            E, Et, V = self.F[pg], self.Ft, len(self.units_e)
        Mp, Mt = self.M[pg], self.Mt
        ne = sum(Et.values()) - sum(E.values())
        nm = sum(c for (k, _), c in Mt.items() if k == kind) - sum(c for (k, _), c in Mp.items() if k == kind)
        pe = (Et.get(unit, 0) - E.get(unit, 0) + 0.5) / (ne + 0.5 * V)
        pm = (Mt.get((kind, unit), 0) - Mp.get((kind, unit), 0) + 0.5) / (nm + 0.5 * V)
        v = math.log(pe / pm)
        self._cache[key] = v
        return v


def edge_tests(recs, gap_idx, em, n_draw, seed, gaps, match="prereg"):
    """Start: after-gap word first unit; End: before-gap word last unit; ALT: after-gap word shares
    its first unit with the line-first word.  Null: matched middle words (same page, same position,
    other lines of the page not adjacent to a gap; fallback same page any middle position; fallback
    same cell).  Edge index EI = (T - null mean) / (T_ref - null mean), T_ref = the gap lines' own
    line-first (start) or line-last (end) words."""
    rng = np.random.default_rng(seed)
    lines = [l for l in em.lines]
    by_pg = collections.defaultdict(list)
    by_cell = collections.defaultdict(list)
    for l in lines:
        by_pg[l["pg"]].append(l)
        by_cell[l["cell"]].append(l)
    gl_by_ln = {l["ln"]: l for l in lines}

    def key_candidates(r, side):
        """Deviation D1 (post hoc): matched word with the same distance from both line ends,
        key (min(j,4), min(n-1-j,4)), edge positions included (so a line-final after-gap word is
        matched with line-final words, a line-first before-gap word with line-first words of lines
        with the same paragraph-initial status).  Fallback same cell, then the prereg matching."""
        n0 = r["n"]
        j0 = r["k"] if side == "s" else r["k"] - 1
        key0 = (min(j0, 4), min(n0 - 1 - j0, 4))
        for pool in (by_pg.get(r["pg"], []), by_cell.get(r["cell"], [])):
            same = []
            for l in pool:
                if l["ln"] == r["ln"]:
                    continue
                adj = set()
                for k in gaps.get(l["ln"], set()):
                    adj |= {k - 1, k}
                n = len(l["words"])
                for j in range(n):
                    if (min(j, 4), min(n - 1 - j, 4)) != key0 or j in adj or has_at(l["words"][j]):
                        continue
                    if j == 0 and l["pi"] != r["pi"]:
                        continue
                    same.append((l, j))
            if same:
                return same
        return mid_candidates(r, side)

    def mid_candidates(r, side):
        """candidate (line, word index) for the matched middle word of a gap record: same page and
        same position; else same page any middle position; else same cell same position; else any."""
        pos = r["k"] if side == "s" else r["k"] - 1          # 0-based index of after/before word
        for pool in (by_pg.get(r["pg"], []), by_cell.get(r["cell"], [])):
            same, anyp = [], []
            for l in pool:
                if l["ln"] == r["ln"]:
                    continue
                adj = set()
                for k in gaps.get(l["ln"], set()):
                    adj |= {k - 1, k}
                for j in range(1, len(l["words"]) - 1):
                    if j in adj or has_at(l["words"][j]):
                        continue
                    (same if j == pos else anyp).append((l, j))
            if same:
                return same
            if anyp:
                return anyp
        return []

    sc_s, sc_e, ref_s, ref_e, alt_obs = [], [], [], [], []
    cand_s, cand_e = [], []
    for gi in gap_idx:
        r = recs[gi]
        after, before = r["B"][0], r["A"][-1]
        sc_s.append(em.score("s", after[0], r["pg"]))
        sc_e.append(em.score("e", before[-1], r["pg"]))
        l = gl_by_ln.get(r["ln"])
        if l is not None and not l["pi"] and not has_at(l["words"][0]):
            ref_s.append(em.score("s", l["words"][0][0], r["pg"]))
        if l is not None and not has_at(l["words"][-1]):
            ref_e.append(em.score("e", l["words"][-1][-1], r["pg"]))
        alt_obs.append(1.0 if after[0] == r["first"][0] else 0.0)
        fn = key_candidates if match == "key" else mid_candidates
        cs = fn(r, "s")
        ce = fn(r, "e")
        cand_s.append([(em.score("s", c[0]["words"][c[1]][0], r["pg"]),
                        1.0 if c[0]["words"][c[1]][0] == c[0]["words"][0][0] else 0.0) for c in cs])
        cand_e.append([em.score("e", c[0]["words"][c[1]][-1], r["pg"]) for c in ce])
    T_s, T_e, A_o = float(np.mean(sc_s)), float(np.mean(sc_e)), float(np.mean(alt_obs))
    ns, ne_, na = [], [], []
    keep_s = [c for c in cand_s if c]
    keep_e = [c for c in cand_e if c]
    for _ in range(n_draw):
        xs = [c[rng.integers(len(c))] for c in keep_s]
        ns.append(np.mean([x[0] for x in xs]))
        na.append(np.mean([x[1] for x in xs]))
        ne_.append(np.mean([c[rng.integers(len(c))] for c in keep_e]))
    out = {}
    for name, T, nv, ref, tail in (("start", T_s, ns, ref_s, "up"), ("end", T_e, ne_, ref_e, "up"),
                                   ("alt", A_o, na, None, "down")):
        nv = np.array(nv)
        mu, sd = float(nv.mean()), float(nv.std(ddof=1))
        z = (T - mu) / sd if sd > 0 else float("nan")
        if tail == "up":
            p = float((1 + np.sum(nv >= T - 1e-12)) / (n_draw + 1))
        else:
            p = float((1 + np.sum(nv <= T + 1e-12)) / (n_draw + 1))
        d = {"T": T, "null_mean": mu, "null_sd": sd, "z": z, "p": p, "n": len(gap_idx)}
        if ref:
            Tr = float(np.mean(ref))
            d["T_ref"] = Tr
            d["EI"] = (T - mu) / (Tr - mu) if Tr != mu else float("nan")
        else:
            d["ratio"] = T / mu if mu else float("nan")
        out[name] = d
    return out


# ------------------------------------------------------------------ full analysis of one corpus
def analyse(tokens, gaps, *, n_perm, seed, n_ref=10, n_swap=200, n_swap_perm=40, n_draw=2000,
            gaussian_p=False, group_of=None, gap_override=None, cells=False, edge=True, extra_refs=False,
            edge_match="prereg", only_edge=False):
    """Everything for one corpus.  gap_override: list of record indices to treat as 'gap' (used by the
    relabelled-junction negative control; those records are taken out of the 'wl' pool)."""
    recs = records(tokens, gaps)
    if gap_override is not None:
        recs = gap_override(recs)
    gap_idx = [i for i, r in enumerate(recs) if r["type"] == "gap"]
    gg = gaps if gap_override is None else _gaps_from_recs(recs)
    if only_edge:
        em = EdgeModel(tokens, gg)
        return {"n_gap": len(gap_idx),
                "edge": edge_tests(recs, gap_idx, em, n_draw, seed + 800, gg),
                "edge_key": edge_tests(recs, gap_idx, em, n_draw, seed + 810, gg, match="key")}
    eng = Engine(recs, group_of=group_of)
    res = {"n_gap": len(gap_idx), "n_wl": sum(r["type"] == "wl" for r in recs),
           "n_brk": sum(r["type"] == "brk" for r in recs)}
    res["gap"] = eng.test(gap_idx, n_perm, seed, gaussian_p)
    zs_wl, zs_br, nw, nb = {m: [] for m in MEASURES}, {m: [] for m in MEASURES}, [], []
    wl0 = br0 = None
    for d in range(n_ref):
        wl = match_wl(recs, gap_idx, seed + 100 + d)
        br = match_brk(recs, gap_idx, seed + 200 + d)
        if d == 0:
            wl0, br0 = wl, br
        rw = eng.test([x for x in wl if x is not None], max(100, n_perm // 4), seed + 300 + d, True)
        rb = eng.test([x for x in br if x is not None], max(100, n_perm // 4), seed + 400 + d, True)
        nw.append(rw["n"])
        nb.append(rb["n"])
        for m in MEASURES:
            zs_wl[m].append(rw.get(m, {}).get("z", float("nan")))
            zs_br[m].append(rb.get(m, {}).get("z", float("nan")))
    res["wl_ref"] = {m: {"z_mean": float(np.nanmean(zs_wl[m])), "z_sd": float(np.nanstd(zs_wl[m])),
                         "z_all": zs_wl[m]} for m in MEASURES}
    res["wl_ref"]["n"] = nw
    res["brk_ref"] = {m: {"z_mean": float(np.nanmean(zs_br[m])), "z_sd": float(np.nanstd(zs_br[m])),
                          "z_all": zs_br[m]} for m in MEASURES}
    res["brk_ref"]["n"] = nb
    res["D_wl"] = dtest(eng, list(zip(gap_idx, wl0)), n_swap, n_swap_perm, seed + 500)
    res["D_brk"] = dtest(eng, list(zip(gap_idx, br0)), n_swap, n_swap_perm, seed + 600)
    if extra_refs:
        # same-line reference: ordinary junctions inside the gap lines only
        sl = match_wl(recs, gap_idx, seed + 700, pool_filter=lambda r: r["gapline"])
        res["sameline_ref"] = eng.test([x for x in sl if x is not None], n_perm, seed + 701, gaussian_p)
        res["D_sameline"] = dtest(eng, list(zip(gap_idx, sl)), n_swap, n_swap_perm, seed + 702)
    if edge:
        em = EdgeModel(tokens, gg)
        res["edge"] = edge_tests(recs, gap_idx, em, n_draw, seed + 800, gg)
        res["edge_key"] = edge_tests(recs, gap_idx, em, n_draw, seed + 810, gg, match="key")
    if cells:
        res["cells"] = {}
        cc = collections.Counter(recs[i]["cell"] for i in gap_idx)
        for cell, n in sorted(cc.items(), key=lambda kv: -kv[1]):
            sub = [i for i in gap_idx if recs[i]["cell"] == cell]
            row = {"n": n}
            if n >= 100:
                row["gap"] = eng.test(sub, n_perm, seed + 900, gaussian_p)
                wl = match_wl(recs, sub, seed + 901)
                row["wl"] = eng.test([x for x in wl if x is not None], n_perm, seed + 902, gaussian_p)
                br = match_brk(recs, sub, seed + 903)
                row["brk"] = eng.test([x for x in br if x is not None], n_perm, seed + 904, gaussian_p)
                if edge:
                    row["edge"] = edge_tests(recs, sub, em, n_draw, seed + 905, gaps)
                    row["edge_key"] = edge_tests(recs, sub, em, n_draw, seed + 906, gaps, match="key")
            res["cells"][cell] = row
    return res


def _gaps_from_recs(recs):
    g = {}
    for r in recs:
        if r["type"] == "gap":
            g.setdefault(r["ln"], set()).add(r["k"])
    return g


# ------------------------------------------------------------------ classification
def classify(res, alpha=0.05):
    """Six-way reading (prereg): coupling (Holm over gap G,P,W, upper), weaker (Holm over D_wl G,P,W),
    edge (Holm over start, end, upper)."""
    cp = holm({m: res["gap"][m]["p"] for m in MEASURES if m in res["gap"]})
    dp = holm({m: res["D_wl"][m]["p"] for m in MEASURES})
    coupled = any(v < alpha for v in cp.values())
    weaker = any(v < alpha for v in dp.values())
    edge = False
    if "edge" in res:
        ep = holm({k: res["edge"][k]["p"] for k in ("start", "end")})
        edge = any(v < alpha for v in ep.values())
    if coupled and not weaker:
        lab = "OPEN-MARKED" if edge else "OPEN"
    elif coupled and weaker:
        lab = "PARTIAL"
    elif weaker:
        lab = "CLOSED" if edge else "CLOSED-UNMARKED"
    else:
        lab = "INDETERMINATE"
    return {"label": lab, "coupled": coupled, "weaker": weaker, "edge": edge,
            "holm_gap": cp, "holm_D": dp}


# ------------------------------------------------------------------ layout and generators
def layout(tokens):
    """Voynich running layout: per line (ln, pg, par, pi, se, cu, n words)."""
    out = []
    for idx in L.groups(tokens, "ln"):
        t0, tl = tokens[idx[0]], tokens[idx[-1]]
        out.append({"ln": t0["ln"], "pg": t0["pg"], "par": t0.get("par"), "pi": bool(t0.get("pi")),
                    "se": tl.get("se"), "cu": tl.get("cu"), "n": len(idx)})
    return out


def prose_stream(name):
    if name == "latin_bede":
        return [list(t["u"]) for t in L.load_corpus("latin_bede", seg="natural", version="10b")]
    return [list(t["u"]) for t in K.real_text(name)]


def _edge_rules_line(words, cal, rng, start=True, end=True, prev_first=None):
    """Round-70 rules on one run of words (lists of letters): LS / ALT at start, LE at end."""
    pl = list(cal["pfx_w"])
    pw = [cal["pfx_w"][k] for k in pl]
    ml = list(cal["marker_w"])
    mw = [cal["marker_w"][k] for k in ml]
    if start and words:
        w0 = words[0]
        if rng.random() < cal["r_ls"]:
            c = rng.choices(pl, weights=pw)[0]
            words[0] = [c] + w0 if (rng.random() < 0.5 or len(w0) < 2) else [c] + w0[1:]
        if prev_first is not None and words[0][0] == prev_first and rng.random() < cal["a_alt"]:
            opts = [x for x in pl if x != prev_first]
            c = rng.choices(opts, weights=[cal["pfx_w"][x] for x in opts])[0]
            words[0] = [c] + words[0]
    if end and words:
        wl = words[-1]
        if rng.random() < cal["r_le"]:
            mk = rng.choices(ml, weights=mw)[0]
            words[-1] = wl + [mk] if (rng.random() < 0.5 or len(wl) < 2) else wl[:-1] + [mk]
    return words


def generate(lay, gaps, stream, mode, gap_rules, seed, cal=CAL70):
    """Lay a word stream (lists of units) on the layout.
    mode 'run': running text across lines; 'line': each line an independent contiguous run;
    'seg': each segment (line cut at its gaps) an independent contiguous run.
    Line-edge rules always (LS/ALT for non-paragraph-initial lines, LE every line); gap_rules: the same
    rules at every gap (segment start after a gap: LS/ALT against the line's first unit; segment end
    before a gap: LE)."""
    rng = random.Random(seed)
    n = len(stream)
    pos = rng.randrange(n)
    toks = []
    prev_first, prev_par = None, None
    for l in lay:
        g = sorted(gaps.get(l["ln"], ()))
        cuts = [0] + g + [l["n"]]
        segs = []
        for a, b in zip(cuts[:-1], cuts[1:]):
            if mode == "seg" or (mode == "line" and a == 0):
                pos = rng.randrange(n)
            segs.append([list(stream[(pos + j) % n]) for j in range(b - a)])
            pos = (pos + (b - a)) % n
        # line edges
        pf = prev_first if (prev_par == l["par"] and not l["pi"]) else None
        segs[0] = _edge_rules_line(segs[0], cal, rng, start=not l["pi"], end=(len(segs) == 1), prev_first=pf)
        if len(segs) > 1:
            segs[-1] = _edge_rules_line(segs[-1], cal, rng, start=False, end=True)
        if gap_rules and len(segs) > 1:
            lf = segs[0][0][0]
            for s in range(len(segs)):
                segs[s] = _edge_rules_line(segs[s], cal, rng, start=(s > 0), end=(s < len(segs) - 1),
                                           prev_first=lf if s > 0 else None)
        words = [w for s in segs for w in s]
        for j, w in enumerate(words):
            toks.append({"w": "".join(w), "u": w, "pg": l["pg"], "ln": l["ln"], "pi": l["pi"] and j == 0,
                         "par": l["par"], "lt": "paragraph", "se": l["se"], "cu": l["cu"], "brk": False})
        prev_first, prev_par = words[0][0], l["par"]
    return K._finish(toks)


def voynich_seg(tokens, gaps, seed):
    """Voynich segment composer: in every gap line, each segment after a gap is replaced by the first
    words of another line of the same page (not paragraph-initial, at least as long; fallback same
    section x Currier), i.e. the segment is written as if it began a new line."""
    rng = random.Random(seed)
    out = [dict(t, u=list(t["u"])) for t in tokens]
    lines = line_list(out)
    by_pg, by_cell = collections.defaultdict(list), collections.defaultdict(list)
    for l in lines:
        if not l["pi"] and l["lt"] == "paragraph":
            by_pg[l["pg"]].append(l)
            by_cell[l["cell"]].append(l)
    for l in lines:
        g = sorted(gaps.get(l["ln"], ()))
        if not g:
            continue
        cuts = g + [len(l["idx"])]
        for a, b in zip(cuts[:-1], cuts[1:]):
            m = b - a
            cand = [x for x in by_pg[l["pg"]] if x["ln"] != l["ln"] and len(x["idx"]) >= m]
            if not cand:
                cand = [x for x in by_cell[l["cell"]] if x["ln"] != l["ln"] and len(x["idx"]) >= m]
            if not cand:
                continue
            src = rng.choice(cand)
            for j in range(m):
                ti, si = l["idx"][a + j], src["idx"][j]
                out[ti]["u"] = list(tokens[si]["u"])
                out[ti]["w"] = tokens[si]["w"]
    return out


def relabel_override(seed):
    """Negative control: real gap junctions become ordinary-free ('real_gap', excluded from all pools),
    and as many ordinary junctions (same page and position bucket, fallback same page) are labelled 'gap'."""
    def f(recs):
        rng = random.Random(seed)
        recs = [dict(r) for r in recs]
        gap_idx = [i for i, r in enumerate(recs) if r["type"] == "gap"]
        for i in gap_idx:
            recs[i]["type"] = "real_gap"
        pick = match_wl(recs, gap_idx, rng.randrange(1 << 30))
        for p in pick:
            if p is not None:
                recs[p]["type"] = "gap"
        return recs
    return f
