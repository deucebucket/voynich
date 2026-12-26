#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 102 section 6: Owner's p = t (bent leg) and f = k as a modifier test.

python3 scripts102/1023_pt_modifier.py [pc] [voynich] [shape]
  pc      : PC-6 on Latin Bede (capitals on paragraph-initial words, Cappelli-style abbreviation bars)
  voynich : 6b (what the modifier predicts) and 6c (same-word frames), pairings t-p, k-f, k-p, t-f
  shape   : 6a (displacement consistency and masked distances on the part-A crop features)
-> results102/pt_modifier.json
"""
import collections
import json
import math
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402

OUT = K.RES / "pt_modifier.json"
FEATS6 = ["pf", "pi_word", "li", "se", "hd", "wlen", "next", "prev", "pos"]
FEATS_PC = ["pf", "pi_word", "li", "wlen", "next", "prev", "pos"]       # no section / hand in Latin
N_RC = 30
N_BOOT = 1000


def load_out():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def save(key, val):
    o = load_out()
    o[key] = val
    K.dump(OUT, o)


# ------------------------------------------------------------------ 6c same-word statistic
def frames(recs, unit, replace_with=None):
    """Prefix / suffix distributions around every occurrence of `unit`, and the de-modified word types."""
    pre, suf, words = collections.Counter(), collections.Counter(), collections.Counter()
    for r in recs:
        u = r["u"]
        for i, s in enumerate(u):
            if s == unit:
                pre["".join(u[:i])[-6:] or "^"] += 1
                suf["".join(u[i + 1:])[:6] or "$"] += 1
                if replace_with is not None:
                    words[tuple(replace_with if x == unit else x for x in u)] += 1
    return pre, suf, words


def same_word(recs, bent, straight, lex=None):
    pb, sb, wb = frames(recs, bent, straight)
    ps, ss, _ = frames(recs, straight)
    if not pb or not ps:
        return None
    if lex is None:
        lex = set(tuple(r["u"]) for r in recs if bent not in r["u"])
    att = sum(1 for w in wb if w in lex) / max(len(wb), 1)
    return dict(js=0.5 * (K._js(pb, ps) + K._js(sb, ss)), js_pre=K._js(pb, ps), js_suf=K._js(sb, ss),
                attested_types=att, n_bent=sum(pb.values()), n_straight=sum(ps.values()))


def rare_common_pairs(recs, n, seed, exclude=()):
    c = K.unit_counts(recs)
    rare = sorted(u for u, v in c.items() if 100 <= v <= 1000 and u not in exclude and u != K.RARE)
    com = sorted(u for u, v in c.items() if v >= 2000 and u not in exclude and u != K.RARE)
    rng = random.Random(seed)
    allp = [(a, b) for a in rare for b in com]
    rng.shuffle(allp)
    return allp[:n]


def boot_pages(recs, seed, n=N_BOOT):
    by = collections.defaultdict(list)
    for r in recs:
        by[r["pg"]].append(r)
    pages = sorted(by)
    rng = random.Random(seed)
    for _ in range(n):
        yield [r for p in (rng.choice(pages) for _ in pages) for r in by[p]]


# ------------------------------------------------------------------ PC-6
def pc6_text():
    recs = K.control("latin_bede")
    rng = random.Random(K.SEED)
    out = []
    for r in recs:
        u = list(r["u"])
        if r["pi"] and u:
            u[0] = u[0] + "^"
        w = "".join(r["u"])
        for suf in ("que", "um", "us"):
            if w.endswith(suf) and len(w) > len(suf) + 1 and not u[0].endswith("^") and rng.random() < 0.5:
                u = u[: len(u) - len(suf)]
                u[-1] = u[-1] + "~"
                break
        out.append(dict(r, u=u))
    return out


def stage_pc():
    recs = pc6_text()
    res = {}
    for mod, tag in (("^", "capital"), ("~", "bar")):
        units = set(u for r in recs for u in r["u"])
        bases = {u[:-1] for u in units if u.endswith(mod)}
        inst = K.instances(recs, lambda s, b=bases, m=mod: (s[:-1] if s.endswith(m) and s[:-1] in b else (s if s in b else None)),
                           lambda s, m=mod: "mod" if s.endswith(m) else "plain")
        rep = K.i2_report(inst, n_null=100, features=FEATS_PC)
        best = max(rep["features"], key=lambda f: rep["features"][f]["real"])
        res[tag] = dict(i2=rep, largest=best)
    # 6c for capitals: correct base vs a wrong base (letter of next frequency rank)
    c = K.unit_counts(recs)
    letters = [u for u, _ in c.most_common() if len(u) == 1]
    caps = sorted(u for u in c if u.endswith("^") and c[u] >= 10)
    wrong = {x: letters[(letters.index(x[:-1]) + 1) % len(letters)] for x in caps if x[:-1] in letters}

    def stat(rs, pairing):
        vals = [same_word(rs, cap, pairing[cap]) for cap in pairing]
        vals = [v for v in vals if v]
        return float(np.mean([v["js"] for v in vals])) if vals else float("nan")
    corr = {x: x[:-1] for x in wrong}
    real_c, real_w = stat(recs, corr), stat(recs, wrong)
    # null: random rare/common pairs (rare 100-1000, common >= 2000)
    nulls = [same_word(recs, a, b)["js"] for a, b in rare_common_pairs(recs, N_RC, 7, exclude=set(caps))]
    wins = 0
    nb = 200
    for rs in boot_pages(recs, 11, nb):
        wins += stat(rs, corr) < stat(rs, wrong)
    res["capital_same_word"] = dict(js_correct=real_c, js_wrong=real_w, null=K.zsumm(real_c, nulls),
                                    correct_wins_boot=wins / nb, n_boot=nb)
    g1 = res["capital"]["largest"] == "pf" and res["capital"]["i2"]["features"]["pf"]["holm"] < 0.05
    g2 = res["bar"]["largest"] in ("pos", "next") and res["bar"]["i2"]["features"][res["bar"]["largest"]]["holm"] < 0.05
    g3 = res["capital_same_word"]["null"]["z"] <= -3
    g4 = res["capital_same_word"]["correct_wins_boot"] >= 0.9
    res["gate"] = dict(capital_pf=bool(g1), bar_position=bool(g2), same_word_z=bool(g3), correct_base=bool(g4),
                       pass_=bool(g1 and g2 and g3 and g4))
    save("pc6", res)
    print(json.dumps(res["gate"]), res["capital"]["largest"], res["bar"]["largest"],
          res["capital_same_word"]["null"]["z"], res["capital_same_word"]["correct_wins_boot"], flush=True)


# ------------------------------------------------------------------ Voynich 6b / 6c
PAIRINGS = {"t-p": ("p", "t"), "k-f": ("f", "k"), "k-p": ("p", "k"), "t-f": ("f", "t")}
BENCH = {"cth-cph": ("cph", "cth"), "ckh-cfh": ("cfh", "ckh"), "ckh-cph": ("cph", "ckh"), "cth-cfh": ("cfh", "cth")}


def stage_voynich():
    recs = K.voynich("C1")
    K.rare_map(recs)
    res = {"6b": {}, "6c": {}}
    for fam in (PAIRINGS, BENCH):
        for name, (bent, straight) in fam.items():
            inst = K.instances(recs, lambda s, b=bent, t=straight: name if s in (b, t) else None,
                               lambda s, b=bent: "bent" if s == b else "straight")
            res["6b"][name] = K.i2_report(inst, n_null=100, features=FEATS6)
            print("6b", name, {f: round(v["z"], 1) for f, v in res["6b"][name]["features"].items()}, flush=True)
    # 6c
    excl = {"p", "t", "k", "f"}
    null_pairs = rare_common_pairs(recs, N_RC, 7, exclude=excl)
    nulls = [same_word(recs, a, b) for a, b in null_pairs]
    for name, (bent, straight) in list(PAIRINGS.items()) + list(BENCH.items()):
        sw = same_word(recs, bent, straight)
        sw["null_js"] = K.zsumm(sw["js"], [v["js"] for v in nulls])
        sw["null_attested"] = K.zsumm(sw["attested_types"], [v["attested_types"] for v in nulls], lower_better=False)
        res["6c"][name] = sw
    res["6c_null_pairs"] = null_pairs
    # pairing comparisons with a page bootstrap
    comp = {}
    for a, b in (("t-p", "k-p"), ("k-f", "t-f"), ("cth-cph", "ckh-cph"), ("ckh-cfh", "cth-cfh")):
        fa, fb = PAIRINGS.get(a) or BENCH[a], PAIRINGS.get(b) or BENCH[b]
        d0 = res["6c"][a]["js"] - res["6c"][b]["js"]
        ds = []
        for rs in boot_pages(recs, 13, N_BOOT):
            x, y = same_word(rs, *fa), same_word(rs, *fb)
            if x and y:
                ds.append(x["js"] - y["js"])
        ds = np.array(ds)
        comp[f"{a} vs {b}"] = dict(diff_js=d0, ci95=[float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))],
                                   share_first_better=float((ds < 0).mean()), n_boot=len(ds))
    res["6c_compare"] = comp
    save("voynich", res)
    print(json.dumps(comp, indent=1), flush=True)


# ------------------------------------------------------------------ 6a shape
def stage_shape():
    meta = json.loads((K.RES / "work" / "partA_meta.json").read_text())
    z = np.load(K.RES / "work" / "partA_feats.npz")
    sys.path.insert(0, str(K.BASE / "scripts102"))
    import importlib
    A = importlib.import_module("1022_partA_clusters")
    X = A.feature_matrix()
    y = np.array([m["eva"] for m in meta])
    mean = {a: X[y == a].mean(0) for a in set(y)}

    def cos(u, v):
        return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))
    real = {"t-p & k-f": cos(mean["p"] - mean["t"], mean["f"] - mean["k"]),
            "k-p & t-f": cos(mean["p"] - mean["k"], mean["f"] - mean["t"])}
    others = sorted(a for a in mean if a not in ("p", "t", "k", "f") and (y == a).sum() >= 100)
    rng = random.Random(K.SEED)
    null = []
    for _ in range(3000):
        a, b, c, d = rng.sample(others, 4)
        null.append(cos(mean[a] - mean[b], mean[c] - mean[d]))
    res = {"displacement": {k: K.zsumm(v, null, lower_better=False) for k, v in real.items()}}
    # masked distances on the 32x32 image embedding (left 40% of columns removed)
    img = z["img"].reshape(-1, 32, 32)[:, :, 13:].reshape(len(meta), -1)
    nrng = np.random.default_rng(K.SEED)

    def mean_dist(ia, ib, cap=300):
        ia = nrng.choice(ia, min(cap, len(ia)), replace=False)
        ib = nrng.choice(ib, min(cap, len(ib)), replace=False)
        A_, B_ = img[ia], img[ib]
        d = (A_ ** 2).sum(1)[:, None] + (B_ ** 2).sum(1)[None] - 2 * A_ @ B_.T
        return float(np.sqrt(np.maximum(d, 0)).mean())
    dist = {}
    for x, (s1, s2) in (("p", ("t", "k")), ("f", ("k", "t"))):
        ix, i1, i2 = np.where(y == x)[0], np.where(y == s1)[0], np.where(y == s2)[0]
        d0 = mean_dist(ix, i1) - mean_dist(ix, i2)
        pool = np.concatenate([i1, i2])
        nl = []
        for s in range(100):
            perm = nrng.permutation(pool)
            nl.append(mean_dist(ix, perm[: len(i1)]) - mean_dist(ix, perm[len(i1):]))
        dist[f"{x}: D({x},{s1}) - D({x},{s2})"] = K.zsumm(d0, nl)
    res["masked_distance"] = dist
    res["n"] = {a: int((y == a).sum()) for a in ("p", "t", "k", "f")}
    save("shape", res)
    print(json.dumps(res, indent=1)[:2000], flush=True)


if __name__ == "__main__":
    st = sys.argv[1:] or ["pc", "voynich", "shape"]
    if "pc" in st:
        stage_pc()
    if "voynich" in st:
        stage_voynich()
    if "shape" in st:
        stage_shape()
