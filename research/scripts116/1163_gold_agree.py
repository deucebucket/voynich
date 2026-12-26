#!/usr/bin/env python3
"""Round 116 step 3: agreement of the two blind gold passes (prereg section 3) and the adjudication queue.

Boundary kappa: per window the distinct L/R grid values of each pass; A and B boundaries matched one-to-one within
+-1 grid line (greedy, nearest first); 2x2 table both / A only / B only / neither (= 41 grid lines - the rest),
pooled over windows; Cohen's kappa.  Exact-line kappa reported too.
Type kappa: Cohen's kappa over types (variants folded) of glyphs whose L and R both match within +-1 (pairs with a
'?' excluded).
Gold: agreed glyphs (L, R = mean of A and B; type if A == B) + an adjudication queue (glyphs of either pass without
a match, and matched glyphs whose types differ), written to results116/gold/adjudicate.json.
Outputs: results116/gold/agreement.json, results116/gold/agreed.json, results116/gold/adjudicate.json.
"""
import collections
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib116 as L  # noqa: E402

RAW = L.RES / "gold" / "raw"
NLINES = int(round(L.WIN / L.GRID)) + 1


def load(prefix):
    out = {}
    for f in sorted(RAW.glob(f"{prefix}*.json")):
        for w in json.loads(f.read_text()):
            gl = []
            for g in w.get("glyphs", []):
                Lb, Rb = int(g[0]), int(g[1])
                if Rb < Lb:
                    Lb, Rb = Rb, Lb
                gl.append(dict(L=Lb, R=Rb, t=L.fold(str(g[2]).strip()) if len(g) > 2 else "?",
                               sure=(g[3] if len(g) > 3 else "unsure")))
            out[w["window"]] = dict(glyphs=sorted(gl, key=lambda g: (g["L"], g["R"])), note=w.get("note", ""))
    return out


def match_points(a, b, tol=1):
    pairs = sorted(((abs(x - y), i, j) for i, x in enumerate(a) for j, y in enumerate(b) if abs(x - y) <= tol))
    ua, ub, m = set(), set(), []
    for d, i, j in pairs:
        if i not in ua and j not in ub:
            ua.add(i); ub.add(j); m.append((i, j))
    return m


def kappa2(both, a_only, b_only, neither):
    N = both + a_only + b_only + neither
    po = (both + neither) / N
    pa, pb = (both + a_only) / N, (both + b_only) / N
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def cohen(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs)
    cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def boundaries(gl):
    return sorted({g["L"] for g in gl} | {g["R"] for g in gl})


def match_glyphs(ga, gb, tol=1):
    pairs = sorted(((abs(x["L"] - y["L"]) + abs(x["R"] - y["R"]), i, j) for i, x in enumerate(ga)
                    for j, y in enumerate(gb) if abs(x["L"] - y["L"]) <= tol and abs(x["R"] - y["R"]) <= tol))
    ua, ub, m = set(), set(), []
    for d, i, j in pairs:
        if i not in ua and j not in ub:
            ua.add(i); ub.add(j); m.append((i, j))
    return m


def main():
    A, B = load("A"), load("B")
    wins = sorted(set(A) & set(B))
    tab = collections.Counter()
    exact = collections.Counter()
    tpairs = []
    agreed, queue = {}, {}
    per_win = {}
    for w in wins:
        ba, bb = boundaries(A[w]["glyphs"]), boundaries(B[w]["glyphs"])
        m = match_points(ba, bb)
        t = dict(both=len(m), a_only=len(ba) - len(m), b_only=len(bb) - len(m))
        t["neither"] = NLINES - t["both"] - t["a_only"] - t["b_only"]
        for k, v in t.items():
            tab[k] += v
        sa, sb = set(ba), set(bb)
        exact["both"] += len(sa & sb)
        exact["a_only"] += len(sa - sb)
        exact["b_only"] += len(sb - sa)
        exact["neither"] += NLINES - len(sa | sb)
        ga, gb = A[w]["glyphs"], B[w]["glyphs"]
        mg = match_glyphs(ga, gb)
        ag, q = [], []
        mi, mj = {i for i, _ in mg}, {j for _, j in mg}
        for i, j in mg:
            x, y = ga[i], gb[j]
            if x["t"] != "?" and y["t"] != "?":
                tpairs.append((x["t"], y["t"]))
            g = dict(L=(x["L"] + y["L"]) / 2, R=(x["R"] + y["R"]) / 2, tA=x["t"], tB=y["t"],
                     t=x["t"] if x["t"] == y["t"] else None)
            ag.append(g)
            if g["t"] is None:
                q.append(dict(kind="type", L=g["L"], R=g["R"], tA=x["t"], tB=y["t"]))
        for i, x in enumerate(ga):
            if i not in mi:
                q.append(dict(kind="A_only", L=x["L"], R=x["R"], tA=x["t"]))
        for j, y in enumerate(gb):
            if j not in mj:
                q.append(dict(kind="B_only", L=y["L"], R=y["R"], tB=y["t"]))
        agreed[w] = ag
        queue[w] = dict(A=ga, B=gb, items=q, noteA=A[w]["note"], noteB=B[w]["note"])
        per_win[w] = dict(nA=len(ga), nB=len(gb), matched=len(mg), **t)
    kb = kappa2(tab["both"], tab["a_only"], tab["b_only"], tab["neither"])
    ke = kappa2(exact["both"], exact["a_only"], exact["b_only"], exact["neither"])
    kt = cohen(tpairs)
    nA = sum(len(A[w]["glyphs"]) for w in wins)
    nB = sum(len(B[w]["glyphs"]) for w in wins)
    nm = sum(len(v) for v in agreed.values())
    res = dict(windows=len(wins), glyphs_A=nA, glyphs_B=nB, glyphs_matched=nm,
               boundary_table=dict(tab), boundary_kappa=round(kb, 4), boundary_kappa_exact=round(ke, 4),
               exact_table=dict(exact), type_pairs=len(tpairs), type_kappa=None if kt is None else round(kt, 4),
               type_agreement=round(sum(a == b for a, b in tpairs) / max(1, len(tpairs)), 4),
               gate_boundary=bool(kb >= 0.6), gate_type=bool(kt is not None and kt >= 0.6),
               adjudication_items=sum(len(v["items"]) for v in queue.values()), per_window=per_win)
    L.dump(L.RES / "gold" / "agreement.json", res, indent=1)
    L.dump(L.RES / "gold" / "agreed.json", agreed, indent=None)
    L.dump(L.RES / "gold" / "adjudicate.json", queue, indent=None)
    L.log("1163_gold_agree", f"windows {len(wins)} A {nA} B {nB} matched {nm}; boundary kappa {kb:.3f} "
          f"(exact {ke:.3f}); type kappa {kt}; adjudication items {res['adjudication_items']}")


if __name__ == "__main__":
    main()
