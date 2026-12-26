#!/usr/bin/env python3
"""Round 85 shared code (prereg scripts85/PREREG85_LABEL_SPELLING.md): is the label o-register a
spelling of the page's own words (a) or a selection of a word class (b)?

A "world" is {page: dict(P=[para word tuples], Pln=[line id per para word], L=[label word tuples])}
plus book-level family counts.  Words are unit tuples.  Initial = w[0], stem = w[1:] (len >= 2).
The stem family of X: tokens with stem X (initial w[0]) plus tokens equal to X (initial "bare").
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections, math, pathlib, sys
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts78"))
import lib78 as G  # noqa: E402

RES = BASE / "results85"; RES.mkdir(exist_ok=True)
MIN_L, MIN_P = 3, 10
FAM_MIN = 5
SPELL_SUB = ("qo", "ch", "sh", "y")
INIT_CLASSES = ("o", "qo", "ch", "sh", "y", "bare", "other")
STATS = ("D", "S1", "S2", "S3", "S3h", "S4", "S4r", "S5", "B", "W", "S8", "covB", "oL")


def is_o(w):
    return len(w) >= 1 and w[0] == "o"


# ------------------------------------------------------------------ worlds
def world_from_units(units, lay=None):
    pages = collections.OrderedDict()
    for i, u in enumerate(units):
        l = u["lay"] if lay is None else lay[i]
        if l not in ("PARA", "LABEL"):
            continue
        d = pages.setdefault(u["pg"], dict(P=[], Pln=[], L=[], bif=u.get("bif", "?")))
        for w in u["words"]:
            w = tuple(w)
            if not w:
                continue
            if l == "PARA":
                d["P"].append(w); d["Pln"].append(u["ln"])
            else:
                d["L"].append(w)
    return finish_world(pages)


def finish_world(pages):
    elig = [g for g, d in pages.items() if len(d["L"]) >= MIN_L and len(d["P"]) >= MIN_P]
    fam_all = collections.defaultdict(collections.Counter)
    for g, d in pages.items():
        d["C"] = collections.Counter(d["P"])
        fp = collections.defaultdict(collections.Counter)
        for w in d["P"]:
            if len(w) >= 2:
                fp[w[1:]][w[0]] += 1
            fp[w]["bare"] += 1
        d["F"] = fp
        d["Ftot"] = {x: sum(c.values()) for x, c in fp.items()}
        for x, c in fp.items():
            fam_all[x].update(c)
        d["bylen"] = collections.defaultdict(list)
        d["bylen_o"] = collections.defaultdict(list)
        for i, w in enumerate(d["P"]):
            d["bylen"][len(w)].append(i)
            if is_o(w):
                d["bylen_o"][len(w)].append(i)
    for d in pages.values():
        d["allidx"] = list(range(len(d["P"]))); d["allo"] = [i for i, w in enumerate(d["P"]) if is_o(w)]
    wc_all = collections.Counter(w for d in pages.values() for w in d["P"])
    o_all = [w for d in pages.values() for w in d["P"] if is_o(w)]
    bifp = collections.defaultdict(list)
    for g, d in pages.items():
        bifp[d["bif"]].append(g)
    return dict(pages=pages, elig=elig, fam_all=fam_all, famtot_all={x: sum(c.values()) for x, c in fam_all.items()},
                wc_all=wc_all, o_all=o_all, bifp=dict(bifp))


def lpo_oshare(W, g, x):
    """o-share of stem x in PARA of all pages except g (None if family < FAM_MIN)."""
    d = W["pages"][g]
    n = W["famtot_all"].get(x, 0) - d["Ftot"].get(x, 0)
    if n < FAM_MIN:
        return None
    no = W["fam_all"][x]["o"] - d["F"].get(x, {}).get("o", 0)
    return no / n


def lpo_count(W, g, w):
    return W["wc_all"].get(w, 0) - W["pages"][g]["C"].get(w, 0)


# ------------------------------------------------------------------ statistics
def page_view(d, removed):
    """counter / family-total accessors of the page PARA set minus removed token indices."""
    if not removed:
        return (lambda w: d["C"].get(w, 0)), (lambda x: d["Ftot"].get(x, 0))
    dc = collections.Counter(); df = collections.Counter()
    for i in removed:
        w = d["P"][i]; dc[w] += 1; df[w] += 1
        if len(w) >= 2:
            df[w[1:]] += 1
    return (lambda w: d["C"].get(w, 0) - dc.get(w, 0)), (lambda x: d["Ftot"].get(x, 0) - df.get(x, 0))


def compute(W, labels, removed=None, pages=None, need_s7=False):
    """labels: {g: [word tuples]}; removed: {g: [para indices]}.  Returns pooled statistics."""
    pages = W["elig"] if pages is None else pages
    acc = collections.Counter()
    s7 = []
    for g in pages:
        L = labels[g]; d = W["pages"][g]
        cw, cf = page_view(d, (removed or {}).get(g))
        for w in L:
            o = is_o(w)
            acc["n"] += 1; acc["o"] += o
            acc["S1"] += cw(w) > 0
            c = lpo_count(W, g, w)
            acc["S2"] += c > 0
            acc["S3"] += math.log10(1 + c); acc["S3h"] += c <= 1
            if len(w) < 2:
                acc["one"] += 1
                continue
            x = w[1:]
            fam = cf(x); exact = cw(w)
            if o:
                acc["n_o_stem"] += 1
                if exact == 0 and fam - exact > 0:
                    acc["S4"] += 1
                if fam > 0:
                    acc["n_S5"] += 1; acc["S5"] += exact > 0
            elif w[0] in SPELL_SUB:
                acc["n_rev"] += 1
                if exact == 0 and cw(("o",) + x) > 0:
                    acc["S4r"] += 1
            if fam > 0:
                k = "o" if o else "n"
                acc["S8n_" + k] += 1; acc["S8x_" + k] += exact > 0
            sh = lpo_oshare(W, g, x)
            if sh is not None:
                acc["nB"] += 1; acc["B"] += sh; acc["W"] += (1.0 if o else 0.0) - sh
        if need_s7:
            stems = {w[1:] for w in L if len(w) >= 2}
            lt = [w for w in L if len(w) >= 2 and w[1:] in stems]
            rm = set((removed or {}).get(g, []))
            pt = [w for i, w in enumerate(d["P"]) if i not in rm and ((len(w) >= 2 and w[1:] in stems) or w in stems)]
            lt = [w for w in lt if cf(w[1:]) > 0]
            if len(lt) >= 2 and pt:
                ol = np.mean([is_o(w) for w in lt]); op = np.mean([is_o(w) for w in pt])
                nl, npr = len(lt), len(pt)
                s7.append((g, float(ol - op), nl * npr / (nl + npr), nl, npr))
    n = acc["n"]
    out = dict(n=n, oL=acc["o"] / n, S1=acc["S1"] / n, S2=acc["S2"] / n, S3=acc["S3"] / n, S3h=acc["S3h"] / n,
               S4=acc["S4"] / max(acc["n_o_stem"], 1), S4r=acc["S4r"] / max(acc["n_rev"], 1),
               S5=acc["S5"] / max(acc["n_S5"], 1), B=acc["B"] / max(acc["nB"], 1), W=acc["W"] / max(acc["nB"], 1),
               S8=acc["S8x_o"] / max(acc["S8n_o"], 1) - acc["S8x_n"] / max(acc["S8n_n"], 1),
               covB=acc["nB"] / n, n_o_stem=acc["n_o_stem"], n_S5=acc["n_S5"], nB=acc["nB"], one=acc["one"],
               n_rev=acc["n_rev"])
    if need_s7:
        out["S7_pages"] = s7
    return out


def init_class(w):
    return w[0] if w[0] in INIT_CLASSES else "other"


def descriptive(W, labels):
    """type-occurrence table by label initial and the stem-matched initial distributions."""
    occ = {k: collections.Counter() for k in ("o", "non_o", "all")}
    lab_init = collections.Counter(); fam_book = collections.Counter(); nb = 0
    lab_init_pg = collections.Counter(); fam_pg = collections.Counter(); npg = 0
    for g in W["elig"]:
        d = W["pages"][g]
        for w in labels[g]:
            k = "o" if is_o(w) else "non_o"
            onp = d["C"].get(w, 0) > 0; inb = lpo_count(W, g, w) > 0
            part_p = part_b = False
            if len(w) >= 2:
                x = w[1:]
                part_p = d["Ftot"].get(x, 0) - d["C"].get(w, 0) > 0
                part_b = (W["famtot_all"].get(x, 0) - d["Ftot"].get(x, 0)) - lpo_count(W, g, w) > 0
            cat = ("on_page" if onp else "elsewhere_in_book" if inb else
                   "partner_on_page_only" if part_p else "partner_in_book_only" if part_b else "neither")
            occ[k][cat] += 1; occ["all"][cat] += 1
            if len(w) < 2:
                continue
            x = w[1:]
            n = W["famtot_all"].get(x, 0) - d["Ftot"].get(x, 0)
            if n >= FAM_MIN:
                nb += 1; lab_init[init_class(w)] += 1
                for c in INIT_CLASSES:
                    cnt = sum(v for kk, v in W["fam_all"][x].items() if (kk if kk in INIT_CLASSES else "other") == c) - \
                          sum(v for kk, v in d["F"].get(x, {}).items() if (kk if kk in INIT_CLASSES else "other") == c)
                    fam_book[c] += cnt / n
            if d["Ftot"].get(x, 0) > 0:
                npg += 1; lab_init_pg[init_class(w)] += 1
                tot = d["Ftot"][x]
                for kk, v in d["F"][x].items():
                    fam_pg[kk if kk in INIT_CLASSES else "other"] += v / tot
    para_all = collections.Counter()
    for g in W["elig"]:
        for w in W["pages"][g]["P"]:
            para_all[init_class(w)] += 1
    npa = sum(para_all.values())
    return dict(occurrence={k: dict(v) for k, v in occ.items()},
                book=dict(n=nb, label={c: lab_init[c] / max(nb, 1) for c in INIT_CLASSES},
                          para_same_stems={c: fam_book[c] / max(nb, 1) for c in INIT_CLASSES}),
                page=dict(n=npg, label={c: lab_init_pg[c] / max(npg, 1) for c in INIT_CLASSES},
                          para_same_stems={c: fam_pg[c] / max(npg, 1) for c in INIT_CLASSES}),
                para_all_tokens={c: para_all[c] / npa for c in INIT_CLASSES})


# ------------------------------------------------------------------ draws
class _Pools:
    """lazy shuffled pools for drawing without replacement (fallback: with replacement)."""
    def __init__(self, rng):
        self.rng = rng; self.sh = {}

    def pick(self, pools, used):
        for key, pool in pools:
            if not pool:
                continue
            q = self.sh.get(key)
            if q is None:
                q = list(pool); self.rng.shuffle(q); self.sh[key] = q
            while q and q[-1] in used:
                q.pop()
            if q:
                return q.pop()
        for key, pool in pools:
            if pool:
                return pool[int(self.rng.integers(len(pool)))]
        return None


def page_rates(W, labels):
    out = {}
    for g in W["elig"]:
        L = labels[g]; P = W["pages"][g]["P"]
        oL = np.mean([is_o(w) for w in L]); oP = np.mean([is_o(w) for w in P])
        out[g] = max(0.0, (oL - oP) / (1 - oP)) if oP < 1 else 0.0
    return out


def draw(W, labels, rng, mode="N", e=None, source="page"):
    """One simulated label set. mode N (random), a (substitute), a2 (prefix variant), b (selection).
    source 'page' or 'bif' (bifolium PARA pool, for the secondary null).  Returns (labels, removed)."""
    new, rem = {}, {}
    for g in W["elig"]:
        d = W["pages"][g]
        used = set(); out = []; eg = 0.0 if e is None else e[g]; PP = _Pools(rng)
        if source == "bif":
            pool = [(h, i) for h in W["bifp"][d["bif"]] for i in range(len(W["pages"][h]["P"]))]
            bylen = collections.defaultdict(list)
            for j, (h, i) in enumerate(pool):
                bylen[len(W["pages"][h]["P"][i])].append(j)
        for w in labels[g]:
            k = len(w)
            if source == "bif":
                j = PP.pick([(("L", k), bylen.get(k, [])), (("L1", k), bylen.get(k - 1, []) + bylen.get(k + 1, [])), (("A",), list(range(len(pool))))], used)
                used.add(j); h, i = pool[j]; src = W["pages"][h]["P"][i]
                if h == g:
                    rem.setdefault(g, []).append(i)
                out.append(src); continue
            sel = mode == "b" and rng.random() < eg
            if sel:
                bo = d["bylen_o"]; allo = d["allo"]
                if allo:
                    i = PP.pick([(("oL", k), bo.get(k, [])), (("oL1", k), bo.get(k - 1, []) + bo.get(k + 1, [])), (("oA",), allo)], used)
                    used.add(i); src = d["P"][i]
                else:
                    src = W["o_all"][int(rng.integers(len(W["o_all"])))]; i = None
            else:
                bl = d["bylen"]
                i = PP.pick([(("L", k), bl.get(k, [])), (("L1", k), bl.get(k - 1, []) + bl.get(k + 1, [])), (("A",), d["allidx"])], used)
                used.add(i); src = d["P"][i]
            if i is not None:
                rem.setdefault(g, []).append(i)
            w2 = src
            if mode in ("a", "a2") and not is_o(src) and rng.random() < eg:
                if mode == "a2" and src[0] not in SPELL_SUB:
                    w2 = ("o",) + src
                else:
                    w2 = ("o",) + src[1:] if len(src) >= 2 else ("o",) + src
            out.append(w2)
        new[g] = out
    return new, rem


def sim_dist(W, labels, mode, seeds, e=None, source="page", s7=False):
    if e is None and mode in ("a", "a2", "b"):
        e = page_rates(W, labels)
    rows = []
    for s in seeds:
        rng = np.random.default_rng(s)
        lab, rem = draw(W, labels, rng, mode, e, source)
        rows.append(compute(W, lab, rem, need_s7=s7))
    return rows


def arr(rows, k):
    return np.array([r[k] for r in rows], float)


def emp_p(obs, null, side):
    null = np.asarray(null, float); n = len(null)
    if side == "up":
        return float((1 + np.sum(null >= obs - 1e-12)) / (n + 1))
    if side == "down":
        return float((1 + np.sum(null <= obs + 1e-12)) / (n + 1))
    m = null.mean()
    return float((1 + np.sum(np.abs(null - m) >= abs(obs - m) - 1e-12)) / (n + 1))


def zrow(obs, null, side):
    null = np.asarray(null, float); m, sd = float(null.mean()), float(null.std(ddof=1))
    return dict(obs=float(obs), null_mean=m, null_sd=sd, z=(obs - m) / sd if sd > 0 else None,
                ratio=obs / m if m else None, p=emp_p(obs, null, side), side=side)


def lam(obs, ra, rb):
    den = rb - ra
    return (obs - ra) / den if abs(den) > 1e-9 else None


def classify(obs, null, ref_a, ref_b):
    """prereg classifier.  obs: stats dict; null: list of stats dicts; ref_a/ref_b: lists."""
    pD = emp_p(obs["oL"], arr(null, "oL"), "up")
    out = dict(pD=pD, D=float(obs["oL"] - arr(null, "oL").mean()))
    if pD >= 0.05:
        out["cls"] = "NONE"; out["lamB"] = out["lamS5"] = None; out["cls_S5"] = "NONE"
        out["pB"] = emp_p(obs["B"], arr(null, "B"), "up")
        return out
    pB = emp_p(obs["B"], arr(null, "B"), "up")
    pS5 = emp_p(obs["S5"], arr(null, "S5"), "two")
    lb = lam(obs["B"], arr(ref_a, "B").mean(), arr(ref_b, "B").mean())
    ls = lam(obs["S5"], arr(ref_a, "S5").mean(), arr(ref_b, "S5").mean())

    def cut(l, p):
        if l is None:
            return "MIXED"
        if l < 0.25 and p >= 0.05:
            return "SPELLING"
        if l > 0.75 and p < 0.05:
            return "SELECTION"
        return "MIXED"
    out.update(pB=pB, pS5=pS5, lamB=lb, lamS5=ls, cls=cut(lb, pB),
               cls_S5=cut(ls, emp_p(obs["S5"], arr(null, "S5"), "up")))
    return out


def evaluate(W, labels, seed0, n_null=200, n_ref=30, obs_removed=None):
    """Full classification of one world (for control runs).  obs_removed: para indices the label set
    was drawn from (simulated label sets on the real page structure), so the observed statistics are
    computed exactly like a null draw and the page pools are not depleted for the null."""
    obs = compute(W, labels, obs_removed)
    null = sim_dist(W, labels, "N", range(seed0, seed0 + n_null))
    ra = sim_dist(W, labels, "a", range(seed0 + 10000, seed0 + 10000 + n_ref))
    rb = sim_dist(W, labels, "b", range(seed0 + 20000, seed0 + 20000 + n_ref))
    c = classify(obs, null, ra, rb)
    c["p_H3"] = emp_p(obs["S5"], arr(null, "S5"), "two")
    c["p_H4"] = emp_p(obs["S4"], arr(null, "S4"), "up")
    c["p_H2"] = c.get("pB")
    c["obs"] = {k: obs[k] for k in ("oL", "B", "W", "S4", "S5", "S1", "S2", "covB")}
    c["ref_a_B"] = float(arr(ra, "B").mean()); c["ref_b_B"] = float(arr(rb, "B").mean())
    return c


def sim_labels(W, labels, mode, seed):
    """A simulated label set on the real page structure: (labels, removed)."""
    rng = np.random.default_rng(seed)
    return draw(W, labels, rng, mode, page_rates(W, labels) if mode != "N" else None)


def sim_world(W, labels, mode, seed):
    """A simulated label set turned into a world (sources removed from PARA): for classifier gates."""
    rng = np.random.default_rng(seed)
    e = page_rates(W, labels)
    lab, rem = draw(W, labels, rng, mode, e)
    pages = collections.OrderedDict()
    for g, d in W["pages"].items():
        rm = set(rem.get(g, []))
        P = [w for i, w in enumerate(d["P"]) if i not in rm]
        Pln = [l for i, l in enumerate(d["Pln"]) if i not in rm]
        pages[g] = dict(P=P, Pln=Pln, L=list(lab.get(g, d["L"])), bif=d["bif"])
    W2 = finish_world(pages)
    return W2, {g: W2["pages"][g]["L"] for g in W2["elig"]}


def sign_flip(rows, n_rand=20000, seed=85999):
    d = np.array([r[1] for r in rows]); w = np.array([r[2] for r in rows])
    D = float((w * d).sum() / w.sum()); k = len(d)
    if k <= 16:
        S = ((np.arange(2 ** k)[:, None] >> np.arange(k)[None, :]) & 1) * 2 - 1
    else:
        S = np.random.default_rng(seed).choice([-1, 1], size=(n_rand, k))
    Dn = (S * (w * d)[None, :]).sum(1) / w.sum()
    return dict(D=D, pages=k, n_pos=int((d > 0).sum()), p=float(np.mean(Dn >= D - 1e-12)))


holm = G.holm
