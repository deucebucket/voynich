#!/usr/bin/env python3
"""Score readers on the frozen round-46 test lines (and validation lines).

    python3 scripts108/1084_score.py <reader> [<reader> ...]     (reader as in 1083_read.py; '<reader>@lm'
                                                                 for the LM-decoded readings of 1086_lm.py)
Per reader: CER vs ZL (with spaces, glyph-only), vs RF1b (raw / folded), word accuracy, 2,000 page-block
bootstrap CIs, the paired difference against v1 as published (same resampled pages), without f35r/f57r,
per stratum, per-unit recall and confusions, line-edge deletion runs, error types (O7), the 30-seed
evaluation null (N2).  Writes results108/score_<reader>.json.
"""
import collections
import json
import random
import sys

import numpy as np

import common108 as C

N_BOOT, N_PERM = 2000, 30
SHIFTED = {"f35r", "f57r"}
STRATA = json.loads((C.R46 / "splits46.json").read_text())["page_strata"]


def load(reader, split="test"):
    if reader.endswith("@lm"):
        d = json.loads((C.VAR / "read" / reader[:-3] / f"{split}_lm.json").read_text())
    else:
        d = json.loads((C.VAR / "read" / reader / f"{split}.json").read_text())
    return d["lines"]


def word_acc(rows):
    e = n = 0
    for _, h, r in rows:
        hw, rw = h.split(" "), r.split(" ")
        e += C.lev(hw, rw)
        n += len(rw)
    return 1 - e / max(1, n)


def page_arrays(rows, f):
    ps = collections.defaultdict(lambda: [0, 0])
    for p, h, r in rows:
        h2, r2 = f(h, r)
        ps[p][0] += C.lev(h2, r2)
        ps[p][1] += len(r2)
    return ps


def boot_idx(pages, seed=C.SEED):
    rng = np.random.default_rng(seed)
    return [rng.integers(0, len(pages), len(pages)) for _ in range(N_BOOT)]


FORMS = {
    "zl_sp": (lambda l: l["zl"], lambda h, r: (h, r)),
    "zl_glyph": (lambda l: l["zl"], lambda h, r: (h.replace(" ", ""), r.replace(" ", ""))),
    "rf_raw_glyph": (lambda l: l["rf"], lambda h, r: (h.replace(" ", ""), r.replace(" ", ""))),
    "rf_fold_glyph": (lambda l: l["rf"] and C.fold_rf(l["rf"]), lambda h, r: (h.replace(" ", ""), r.replace(" ", ""))),
    "rf_fold_sp": (lambda l: l["rf"] and C.fold_rf(l["rf"]), lambda h, r: (h, r)),
}


def cer_table(lines, ref_lines=None, exclude=()):
    """{form: {cer, ci95, edits, ref}} (+ paired diff vs ref_lines: ref - this)."""
    out = {}
    pages = sorted({l["page"] for l in lines if l["page"] not in exclude})
    idx = boot_idx(pages)
    for k, (getref, f) in FORMS.items():
        rows = [(l["page"], l["hyp"], getref(l)) for l in lines if getref(l) and l["page"] not in exclude]
        ps = page_arrays(rows, f)
        E = np.array([ps[p][0] for p in pages], float); Nn = np.array([ps[p][1] for p in pages], float)
        bs = [E[i].sum() / Nn[i].sum() for i in idx]
        o = dict(cer=float(E.sum() / Nn.sum()), edits=int(E.sum()), ref=int(Nn.sum()),
                 ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
        if ref_lines is not None:
            rmap = {l["id"]: l for l in ref_lines}
            rows2 = [(l["page"], rmap[l["id"]]["hyp"], getref(l)) for l in lines if getref(l) and l["page"] not in exclude]
            ps2 = page_arrays(rows2, f)
            E2 = np.array([ps2[p][0] for p in pages], float)
            ds = [E2[i].sum() / Nn[i].sum() - E[i].sum() / Nn[i].sum() for i in idx]
            o["diff_v1_minus_this"] = float(E2.sum() / Nn.sum() - E.sum() / Nn.sum())
            o["diff_ci95"] = [float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))]
        out[k] = o
    rows = [(l["page"], l["hyp"], l["zl"]) for l in lines if l["page"] not in exclude]
    out["word_acc_zl"] = word_acc(rows)
    return out


def units_report(lines):
    """per ZL unit: count, matched, substituted, deleted; confusion pairs; insertions."""
    cnt, ok, sub, dele = (collections.Counter() for _ in range(4))
    conf, ins = collections.Counter(), collections.Counter()
    edge_runs, n_edits = 0, 0
    types = collections.Counter()
    for l in lines:
        h, r = l["hyp"], l["zl"]
        d, ops = C.levenshtein_ops(h, r)
        n_edits += d
        # deletion runs >= 4 in the first / last fifth of the reference line
        run, run_start = [], None
        flagged = set()
        for k, (op, a, b, ai, bi) in enumerate(ops):
            if op == "D":
                run.append(bi)
            else:
                if len(run) >= 4 and (run[0] < 0.2 * len(r) or run[-1] >= 0.8 * len(r)):
                    flagged.update(run)
                run = []
        if len(run) >= 4 and (run[0] < 0.2 * len(r) or run[-1] >= 0.8 * len(r)):
            flagged.update(run)
        edge_runs += len(flagged)
        for op, a, b, ai, bi in ops:
            if b is not None:
                cnt[b] += 1
            if op == "=":
                ok[b] += 1
            elif op == "S":
                sub[b] += 1; conf[(b, a)] += 1
                types[err_type(b, a)] += 1
            elif op == "D":
                dele[b] += 1
                types["edge deletion run" if bi in flagged else ("word break deleted" if b == " " else
                                                                  "deletion (" + err_class(b) + ")")] += 1
            elif op == "I":
                ins[a] += 1
                types["word break inserted" if a == " " else "insertion"] += 1
    per = {C.unit_disp(u): dict(n=cnt[u], recall=ok[u] / cnt[u], sub=sub[u], dele=dele[u]) for u in cnt}
    return dict(per_unit=dict(sorted(per.items(), key=lambda kv: -kv[1]["n"])),
                top_confusions=[(C.unit_disp(b), C.unit_disp(a), n) for (b, a), n in conf.most_common(25)],
                insertions={C.unit_disp(a): n for a, n in ins.most_common(15)},
                edge_deletion_run_edits=edge_runs, edits=n_edits,
                edge_share=edge_runs / max(1, n_edits),
                error_types=dict(types.most_common()))


GALLOWS = set("tkpfTKPF")


def err_class(u):
    if C.odd(u) or u in "gbxhcvjuwz":
        return "rare glyph"
    if u in GALLOWS:
        return "gallows/bench"
    return "common glyph"


def err_type(ref, hyp):
    pair = {ref, hyp}
    if pair == {"o", "a"}:
        return "o/a"
    if pair == {"C", "S"}:
        return "ch/sh"
    if pair == {"y", "o"}:
        return "y/o"
    if pair <= GALLOWS:
        return "gallows/bench"
    if " " in pair:
        return "word break vs glyph"
    if C.odd(ref) or ref in "gbxhcvjuwz":
        return "rare glyph"
    return "other substitution"


def eval_null(lines, seed=C.SEED):
    real = C.cer([(l["hyp"], l["zl"]) for l in lines])[2]
    rng = random.Random(seed)
    items = [(l["page"], l) for l in lines]
    tr = __import__("1082_train")
    vals = []
    for k in range(N_PERM):
        perm = tr.shuffle_labels([(l["name"], None, l["zl"], l["page"]) for l in lines], seed + k)
        vals.append(C.cer([(l["hyp"], p[2]) for l, p in zip(lines, perm)])[2])
    m, sd = float(np.mean(vals)), float(np.std(vals, ddof=1))
    return dict(real=real, null_mean=m, null_sd=sd, null_min=float(min(vals)), z=(real - m) / sd, ratio=real / m,
                below_all=bool(real < min(vals)), seeds=N_PERM)


def main():
    v1 = load("v1pub")
    for reader in sys.argv[1:]:
        lines = load(reader)
        res = dict(reader=reader, n_lines=len(lines),
                   test=cer_table(lines, v1),
                   test_without_f35r_f57r=cer_table(lines, v1, exclude=SHIFTED))
        strata = collections.defaultdict(list)
        for l in lines:
            strata[STRATA[l["page"]]].append(l)
        res["strata"] = {s: dict(cer=C.cer([(l["hyp"], l["zl"]) for l in ls])[2], lines=len(ls),
                                 pages=len({l["page"] for l in ls})) for s, ls in sorted(strata.items())}
        res["units"] = units_report(lines)
        res["units_without_f35r_f57r"] = units_report([l for l in lines if l["page"] not in SHIFTED])
        res["n2"] = eval_null(lines)
        try:
            val = load(reader, "val")
            res["val"] = dict(cer_zl_sp=C.cer([(l["hyp"], l["zl"]) for l in val])[2], lines=len(val))
        except FileNotFoundError:
            pass
        C.dump(C.RESULTS / f"score_{reader.replace('+', '_')}.json", res)
        t = res["test"]["zl_sp"]
        print(reader, "CER", round(t["cer"], 4), [round(x, 4) for x in t["ci95"]], "diff",
              round(t.get("diff_v1_minus_this", 0), 4), [round(x, 4) for x in t.get("diff_ci95", [0, 0])],
              "val", res.get("val"), "N2 z", round(res["n2"]["z"], 1))


if __name__ == "__main__":
    main()
