#!/usr/bin/env python3
"""Round 50 exploratory checks (not preregistered tests; labelled as such in the report):
E1 paragraph-final rhyme under the prereg null (paragraph order within page) and a
   page-free null (paragraph-final words permuted across all pages), 1,000 each;
E2 line-initial glyph agreement by gap 1-4 (all, no paragraph start in the span, per
   section, per Currier, per first glyph), with a within-page line-order null (200);
E3 M2 r_s with fixed vowel sets {a,e,o,y} and {a,e,o,y,i} instead of Sukhotin.
Writes results50/exploratory50.json."""
import sys, json, random, collections
import numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import common50 as C  # noqa: E402

voy = C.voynich()
lines = [[voy[i] for i in l] for l in C.L.line_units(voy)]
OUT = {}

# E1
last = {}
for i, l in enumerate(lines):
    last[(l[0]["pg"], l[0]["par"])] = i
pf = sorted(last.values())
words = [lines[i][-1] for i in pf]
pages = [lines[i][0]["pg"] for i in pf]


def e2(t):
    return tuple(t["u"][-2:]) if len(t["u"]) >= 2 else None


def pstat(ws):
    h = n = 0
    for k in range(len(ws) - 1):
        if pages[k] != pages[k + 1]:
            continue
        a, b = e2(ws[k]), e2(ws[k + 1])
        if a is None or b is None:
            continue
        n += 1
        h += a == b and ws[k]["w"] != ws[k + 1]["w"]
    return h / n, n


real, npairs = pstat(words)
by_pg = collections.defaultdict(list)
for k, p in enumerate(pages):
    by_pg[p].append(k)
glob, within = [], []
for s in range(1000):
    rng = random.Random(C.SEED0 + s)
    w = words[:]
    rng.shuffle(w)
    glob.append(pstat(w)[0])
    w = words[:]
    for ks in by_pg.values():
        perm = ks[:]
        rng.shuffle(perm)
        for a, b in zip(ks, perm):
            w[a] = words[b]
    within.append(pstat(w)[0])
OUT["E1_paragraph_final_rhyme"] = {"pairs": npairs, "within_page_order_null": C.summ(real, within),
                                   "across_pages_null": C.summ(real, glob)}


# E2
def first_rates(sel=lambda a: True, gaps=(1, 2, 3, 4), excl_pi=False, ls=None):
    ls = ls or lines
    out = {}
    for g in gaps:
        h = t = 0
        for i in range(len(ls) - g):
            a, b = ls[i], ls[i + g]
            if a[0]["pg"] != b[0]["pg"] or not sel(a):
                continue
            if excl_pi and any(ls[k][0]["pi"] for k in range(i, i + g + 1)):
                continue
            h += a[0]["u"][0] == b[0]["u"][0]
            t += 1
        out[g] = h / max(t, 1)
    return out


E2 = {"all": first_rates(), "no_paragraph_start_in_span": first_rates(excl_pi=True)}
E2["section"] = {se: first_rates(lambda l, se=se: l[0]["se"] == se) for se in sorted({l[0]["se"] for l in lines})}
E2["currier"] = {cu: first_rates(lambda l, cu=cu: l[0]["cu"] == cu) for cu in "AB"}
# null: line order within page
pg_lines = collections.defaultdict(list)
for l in lines:
    pg_lines[l[0]["pg"]].append(l)
nulls = []
for s in range(200):
    rng = random.Random(C.SEED0 + s)
    ls = []
    for p in pg_lines:
        x = pg_lines[p][:]
        rng.shuffle(x)
        ls.extend(x)
    nulls.append(first_rates(ls=ls, gaps=(1, 2)))
E2["null_gap1"] = C.summ(E2["all"][1], [x[1] for x in nulls], upper=False)
E2["null_gap2"] = C.summ(E2["all"][2], [x[2] for x in nulls])
c, c1, c2 = collections.Counter(), collections.Counter(), collections.Counter()
for i in range(len(lines) - 2):
    if lines[i][0]["pg"] != lines[i + 2][0]["pg"]:
        continue
    x = lines[i][0]["u"][0]
    c[x] += 1
    c1[x] += lines[i + 1][0]["u"][0] == x
    c2[x] += lines[i + 2][0]["u"][0] == x
E2["by_first_glyph"] = {x: {"n": n, "gap1": c1[x] / n, "gap2": c2[x] / n} for x, n in c.most_common(10)}
OUT["E2_line_initial_glyph"] = E2

# E3
E3 = {}
for vs in (["a", "e", "o", "y"], ["a", "e", "o", "y", "i"]):
    v = C.View(voy)
    v.syl = np.array([C.syllables(t["u"], set(vs)) for t in voy])
    cs, _ = C.m2_cv(v, C.tok_arrays(v))
    ns = [C.m2_cv(v, C.tok_arrays(v, v.word_perm(np.random.default_rng(C.SEED0 + s), "page")))[0]
          for s in range(200)]
    E3["".join(vs)] = {"CV_s": cs, "null": float(np.mean(ns)), "r_s": cs / float(np.mean(ns)),
                       "test": C.summ(cs, ns, upper=False)}
OUT["E3_vowel_sets"] = E3
json.dump(OUT, open(C.RES / "exploratory50.json", "w"), indent=1)
print(json.dumps({"E1": OUT["E1_paragraph_final_rhyme"], "E2all": E2["all"], "E2nopi": E2["no_paragraph_start_in_span"],
                  "g1": E2["null_gap1"], "g2": E2["null_gap2"], "E3": {k: x["r_s"] for k, x in E3.items()}}, indent=0))
