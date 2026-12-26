#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 103 section 6: leg-landing census (descriptive).  Reads the two blind passes
(results103/landing/blind_pass_A.json, _B.json), the main eye pass on the split gallows
(eye_pass_main.json) and the case lists; writes results103/landings.json and landing_sheet.png.
Consensus = the two blind coders agree; otherwise 'disputed' (for S cases the main pass breaks the tie
when it agrees with one blind coder)."""
import sys, json, pathlib, collections, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np, cv2
from scipy.stats import fisher_exact

LD = c.RES / "landing"
FIELDS = ["near_landing", "far_descends", "far_landing", "bench_under_far_end", "bench_elsewhere_under_bar", "bar_visible"]
BENCH_UNITS = {"ch", "sh", "cth", "ckh", "cph", "cfh"}


def kappa(a, b):
    labs = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = collections.Counter(a), collections.Counter(b)
    pe = sum(pa[l] * pb[l] for l in labs) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def perm_assoc(labels, values, groups, rng, n=1000, cat=False):
    """association of a binary/categorical label with a variable; statistic = chi-square-like
    between-group spread (categorical) or |mean difference| (numeric, label binary); null permutes
    labels within groups."""
    labels, values = np.array(labels), np.array(values, dtype=object if cat else float)

    def stat(lb):
        if cat:
            tab = collections.Counter(zip(lb, values))
            rows, cols = sorted(set(lb)), sorted(set(values), key=str)
            N = len(lb)
            chi = 0.0
            for r in rows:
                for cc in cols:
                    e = sum(tab[(r, k)] for k in cols) * sum(tab[(q, cc)] for q in rows) / N
                    if e > 0:
                        chi += (tab[(r, cc)] - e) ** 2 / e
            return chi
        u = sorted(set(lb))
        if len(u) < 2:
            return 0.0
        return abs(values[lb == u[0]].mean() - values[lb == u[1]].mean())
    obs = stat(labels)
    null = []
    grp = collections.defaultdict(list)
    for i, g in enumerate(groups):
        grp[g].append(i)
    for _ in range(n):
        lb = labels.copy()
        for ids in grp.values():
            lb[ids] = labels[rng.permutation(ids)]
        null.append(stat(lb))
    null = np.array(null)
    sd = null.std(ddof=1)
    return dict(obs=float(obs), mean=float(null.mean()), sd=float(sd), z=float((obs - null.mean()) / sd) if sd > 0 else None,
                p=float((1 + np.sum(null >= obs)) / (n + 1)))


def holm(ps):
    keys = sorted(ps, key=lambda k: ps[k])
    m, out, run = len(keys), {}, 0.0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out


def main():
    A = json.loads((LD / "blind_pass_A.json").read_text())["cases"]
    B = json.loads((LD / "blind_pass_B.json").read_text())["cases"]
    M = json.loads((LD / "eye_pass_main.json").read_text())["cases"]
    cases = {x["id"]: x for x in json.loads((LD / "cases.json").read_text())}
    sid = json.loads((LD / "split_ids.json").read_text())
    split_idx = {r["locus"]: r for r in json.loads((c.RES / "split" / "index.json").read_text())}
    lines17 = {r["line_id"]: r for r in json.loads((c.BASE / "results17" / "measure.json").read_text())["records"]}
    ids = sorted(A)
    agree = {}
    for f in FIELDS:
        a = [str(A[i].get(f)) for i in ids]; b = [str(B[i].get(f)) for i in ids]
        agree[f] = dict(raw=float(np.mean([x == y for x, y in zip(a, b)])), kappa=float(kappa(a, b)))
    fam = lambda v: "bench_type" if v in ("bench", "c-c", "c-o") else str(v)
    for f in ("near_landing", "far_landing"):
        a = [fam(A[i].get(f)) for i in ids]; b = [fam(B[i].get(f)) for i in ids]
        agree[f + "_merged"] = dict(raw=float(np.mean([x == y for x, y in zip(a, b)])), kappa=float(kappa(a, b)),
                                    note="bench, c-c and c-o merged into one bench-type family (Owner: [project hypothesis, see Research Questions in the ledger])")
    s_ids = [i for i in ids if i.startswith("S")]
    agree_main = {f: float(np.mean([str(M[i].get(f)) in (str(A[i].get(f)), str(B[i].get(f))) for i in s_ids]))
                  for f in FIELDS if f != "bar_visible"}
    for f in ("near_landing", "far_landing"):
        agree_main[f + "_merged_vs_A"] = float(np.mean([fam(M[i].get(f)) == fam(A[i].get(f)) for i in s_ids]))
        agree_main[f + "_merged_vs_B"] = float(np.mean([fam(M[i].get(f)) == fam(B[i].get(f)) for i in s_ids]))
    split_merged = {i: {f: (fam(M[i][f]) if fam(M[i][f]) == fam(A[i].get(f)) else "disputed") for f in ("near_landing", "far_landing")}
                    for i in s_ids}
    cons, disputes = {}, []
    for i in ids:
        r = {}
        for f in FIELDS:
            a, b = A[i].get(f), B[i].get(f)
            if a == b:
                r[f] = a
            elif i in M and M[i].get(f) in (a, b):
                r[f] = M[i][f]
            else:
                r[f] = "disputed"; disputes.append(dict(id=i, field=f, A=a, B=b, main=M.get(i, {}).get(f)))
        cons[i] = r
    rows = []
    for i in ids:
        if i.startswith("S"):
            loc = sid[i]; meta = split_idx[loc]
            hd = se = None
            rows.append(dict(id=i, kind="split", type="split", locus=loc, line_initial=True, para_first=bool(meta.get("para_first")),
                             hand=hd, section=se, L=None, **cons[i]))
        else:
            x = cases[i]
            r17 = lines17.get(x["line_id"], {})
            rows.append(dict(id=i, kind="long_bar", type=x["type"], locus=x["line_id"], line_initial=x["w"] == 0,
                             para_first=bool(r17.get("pi")), hand=x["hd"], section=x["se"], L=x["L"], word=x["word"], **cons[i]))
    use = [r for r in rows if r["bar_visible"] == "yes"]
    counts = {}
    for key in ("type", "hand", "section"):
        counts[key] = {}
        for g in sorted({str(r[key]) for r in use}):
            sub = [r for r in use if str(r[key]) == g]
            counts[key][g] = dict(n=len(sub), near=dict(collections.Counter(r["near_landing"] for r in sub)),
                                  far_descends=dict(collections.Counter(r["far_descends"] for r in sub)),
                                  far=dict(collections.Counter(r["far_landing"] for r in sub)))
    # relation of "far end descends" to measurable variables (long bars only; split gallows mostly descend by definition)
    rng = np.random.default_rng(c.SEED + 9)
    lb = [r for r in use if r["kind"] == "long_bar" and r["far_descends"] in ("yes", "no", "partial")]
    lab = ["down" if r["far_descends"] in ("yes", "partial") else "up" for r in lb]
    grp = [r["type"] for r in lb]
    rel = {}
    if len(set(lab)) > 1:
        rel["reach_length"] = perm_assoc(lab, [r["L"] for r in lb], grp, rng)
        rel["line_initial"] = perm_assoc(lab, [str(r["line_initial"]) for r in lb], grp, rng, cat=True)
        rel["paragraph_first_line"] = perm_assoc(lab, [str(r["para_first"]) for r in lb], grp, rng, cat=True)
        rel["hand"] = perm_assoc(lab, [str(r["hand"]) for r in lb], grp, rng, cat=True)
        rel["section"] = perm_assoc(lab, [str(r["section"]) for r in lb], grp, rng, cat=True)
        rel["bench_elsewhere_under_bar"] = perm_assoc(lab, [str(r["bench_elsewhere_under_bar"]) for r in lb], grp, rng, cat=True)
        hh = holm({k: v["p"] for k, v in rel.items()})
        for k in rel:
            rel[k]["p_holm"] = hh[k]
    rel_n = dict(n=len(lb), down=lab.count("down"), up=lab.count("up"))
    # withdrawn rule, descriptive 2x2 over all visible cases
    tab = collections.Counter()
    counter = []
    for r in use:
        d = r["far_descends"] in ("yes", "partial")
        bch = r["bench_under_far_end"]
        if r["far_descends"] in ("unclear", "disputed") or bch in ("unclear", "disputed"):
            continue
        tab[(d, bch == "yes")] += 1
        if d and bch != "yes":
            counter.append(dict(id=r["id"], locus=r["locus"], why="leg down, no bench under far end"))
    t = [[tab[(True, True)], tab[(True, False)]], [tab[(False, True)], tab[(False, False)]]]
    fe = fisher_exact(t) if sum(map(sum, t)) else (None, None)
    two = dict(table={"down_bench": t[0][0], "down_nobench": t[0][1], "notdown_bench": t[1][0], "notdown_nobench": t[1][1]},
               P_bench_given_down=t[0][0] / max(1, t[0][0] + t[0][1]),
               P_down_given_bench=t[0][0] / max(1, t[0][0] + t[1][0]),
               fisher_odds=None if fe[0] is None or (isinstance(fe[0], float) and math.isinf(fe[0])) else float(fe[0]),
               fisher_p=None if fe[1] is None else float(fe[1]), counterexamples=counter,
               label="descriptive; rule withdrawn by Owner")
    # slide baseline: bench-type unit under a random position at the same bar length (transcription boxes)
    L103 = [l for l in c.jload("measure.json")["lines"]]
    obs_b, null_b = [], []
    for l in L103:
        gl = [b for w in l["glyphs"] for b in w]
        us = [u for w in l["units"][:l["nv"]] for u in w]
        for b in l["bars"]:
            if not (b["traced"] and b["type"] in c.TEST and (b["xr"] - b["xb"]) / l["p"] >= 1.0):
                continue
            def under(x):
                for j, (a, z) in enumerate(gl):
                    if a - 0.05 * l["p"] <= x <= z + 0.05 * l["p"]:
                        return us[j] in BENCH_UNITS
                return False
            obs_b.append(under(b["xr"]))
            Lp = b["xr"] - b["leg"]
            for _ in range(200):
                leg = rng.uniform(l["x0"], max(l["x0"], l["x1"] - Lp))
                null_b.append(under(leg + Lp))
    base = dict(n_bars=len(obs_b), observed=float(np.mean(obs_b)) if obs_b else None, slide_mean=float(np.mean(null_b)) if null_b else None,
                note="bench-type unit (ch sh cth ckh cph cfh) under the traced bar end, from transcription glyph boxes")
    out = dict(agreement_blind=agree, agreement_main_vs_blind_on_splits=agree_main, n_cases=len(rows), n_bar_visible=len(use),
               counts=counts, relation_far_descends=dict(n=rel_n, tests=rel), withdrawn_rule_2x2=two, slide_baseline=base,
               split_merged_main_and_A=split_merged,
               split_merged_counts={f: dict(collections.Counter(v[f] for v in split_merged.values())) for f in ("near_landing", "far_landing")},
               disputes=disputes, cases=rows)
    c.jdump(out, "landings.json")
    # contact sheet grouped by far-end landing
    groups = collections.defaultdict(list)
    for r in use:
        key = r["far_landing"] if r["far_descends"] in ("yes", "partial") else ("far end stays up" if r["far_descends"] == "no" else r["far_descends"])
        groups[key].append(r)
    blocks = []
    Wd = 1200
    for key in sorted(groups, key=lambda k: -len(groups[k])):
        head = np.full((30, Wd, 3), 235, np.uint8)
        cv2.putText(head, f"far end: {key}  (n={len(groups[key])})", (6, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        blocks.append(head)
        tiles = []
        for r in groups[key]:
            im = cv2.imread(str(LD / "crops" / f"{r['id']}.png"))
            s = min(160 / im.shape[0], 290 / im.shape[1])
            im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)))
            tile = np.full((182, 300, 3), 255, np.uint8)
            tile[20:20 + im.shape[0], :im.shape[1]] = im
            cv2.putText(tile, f"{r['id']} {r['locus']} {r['type']} near:{r['near_landing']}", (2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 0, 150), 1)
            tiles.append(tile)
        for i in range(0, len(tiles), 4):
            row = tiles[i:i + 4] + [np.full((182, 300, 3), 255, np.uint8)] * (4 - len(tiles[i:i + 4]))
            blocks.append(np.hstack(row))
    cv2.imwrite(str(c.RES / "landing_sheet.png"), np.vstack(blocks))
    print(json.dumps({k: out[k] for k in ("agreement_blind", "agreement_main_vs_blind_on_splits", "n_cases", "n_bar_visible")}, indent=1))
    print(json.dumps(counts["type"], indent=1)); print(json.dumps(out["relation_far_descends"], indent=1)); print(json.dumps(two, indent=1)); print(base); print(json.dumps(out["split_merged_counts"])); print(json.dumps(agree_main))


if __name__ == "__main__":
    main()
