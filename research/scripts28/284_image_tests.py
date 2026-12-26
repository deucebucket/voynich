#!/usr/bin/env python3
"""Round 28 step 4: Q1-Q3 on the image feature, and the two synthetic controls (PREREG28).

Reads results28/gallows_meta.json, results28/features.json, results28/feature_validation_heldout.json.
Writes results28/image_tests.json.
"""
import collections
import importlib.util
import json
import math
import multiprocessing as mp

import numpy as np

import common28 as C

spec = importlib.util.spec_from_file_location("F", C.BASE / "scripts28" / "282_feature.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
V = importlib.util.spec_from_file_location("V", C.BASE / "scripts28" / "283_v101.py")
V101 = importlib.util.module_from_spec(V)
V.loader.exec_module(V101)

BASE_F = V101.BASE_F
CTX_F = V101.CTX_F
MINC = V101.MINC


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def rows_from(recs, feats):
    maxline = collections.Counter()
    for r in recs:
        maxline[r["page"]] = max(maxline[r["page"]], int(r["line"].split(":")[1]))
    out = []
    for r in recs:
        f = feats[r["id"]]
        if f.get("left") is None:
            continue
        out.append(dict(id=r["id"], page=r["page"], line=r["line"], letter=r["unit"], hand=r["hand"] or "?", word=r["word"],
                        prev=r["prev"], next=r["next"],
                        wpos="alone" if r["wlen"] == 1 else "initial" if r["pos"] == 0 else "final" if r["pos"] == r["wlen"] - 1 else "medial",
                        par_first_line=r["par_first_line"], line_initial_word=r["line_initial_word"],
                        line_final_word=r["line_final_word"], rel_word=r["word_i"] / max(1, r["n_words_line"] - 1),
                        rel_line=int(r["line"].split(":")[1]) / maxline[r["page"]],
                        left=f["left"], loops=min(f.get("loops", 0), 3), present="present" if f["left"] != "none" else "absent"))
    return out


def q1(rows):
    out = {}
    for let in ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh"):
        rs = [r for r in rows if r["letter"] == let]
        n = len(rs)
        c = collections.Counter(r["left"] for r in rs)
        lc = collections.Counter(r["loops"] for r in rs)
        out[let] = dict(n=n, left={k: dict(n=c[k], share=c[k] / n if n else None, ci95=wilson(c[k], n)) for k in F.CLASSES},
                        loops={str(k): v for k, v in sorted(lc.items())},
                        by_hand={hd: dict(collections.Counter(r["left"] for r in rs if r["hand"] == hd)) for hd in sorted({r["hand"] for r in rs})})
    return out


def control(rows, recs_by_id, kind, pool):
    """pooled k t p f crops whose feature says the left element is present; erase it by a rule; re-measure; Q3."""
    pool_rows = [dict(r) for r in rows if r["letter"] in C.LETTERS and r["left"] != "none"]
    top_next = collections.Counter(r["next"] for r in pool_rows).most_common(1)[0][0]
    rng = np.random.default_rng(1 if kind == "context" else 2)
    page_p = {p: rng.uniform(0, 0.6) for p in sorted({r["page"] for r in pool_rows})}
    out_rows, n_erased = [], 0
    for r in pool_rows:
        pr = (0.6 if r["next"] == top_next else 0.1) if kind == "context" else page_p[r["page"]]
        if rng.random() < pr:
            e = F.erase_left(C.full_crop(recs_by_id[r["id"]]))
            if e is None:
                continue
            m = F.measure(e)
            if m.get("left") is None:
                continue
            r["present"] = "present" if m["left"] != "none" else "absent"
            n_erased += 1
        out_rows.append(r)
    base = BASE_F + [("letter", "cat")]
    res = dict(kind=kind, rule=(f"erase with p=0.6 if next unit == '{top_next}', else 0.1" if kind == "context"
                                 else "erase with a page-specific probability ~ U(0, 0.6)"),
               n=len(out_rows), n_erased=n_erased, outcome=dict(collections.Counter(r["present"] for r in out_rows)))
    res["Q3"] = C.gain_test(out_rows, "present", base, CTX_F, MINC, pool=pool)
    hands = {}
    for hd in sorted({r["hand"] for r in out_rows}):
        sub = [r for r in out_rows if r["hand"] == hd]
        cc = collections.Counter(r["present"] for r in sub)
        if len(sub) >= 60 and sum(1 for v in cc.values() if v >= 10) >= 2:
            hands[hd] = C.gain_test(sub, "present", base, CTX_F, MINC, pool=pool)
        else:
            hands[hd] = dict(n=len(sub), skipped=True)
    res["within_hand"] = hands
    nh = sum(1 for v in hands.values() if "p" in v and v["p"] < 0.05)
    called_variant = res["Q3"]["p"] < 0.01 and nh >= 2
    res["called_variant"] = called_variant
    res["pass"] = called_variant if kind == "context" else res["Q3"]["p"] >= 0.01
    print(kind, res["rule"], res["n"], res["n_erased"], res["outcome"], round(res["Q3"]["gain"], 5), res["Q3"]["p"],
          {h: (round(v["gain"], 5), v["p"]) for h, v in hands.items() if "p" in v}, "PASS" if res["pass"] else "FAIL", flush=True)
    return res


def main():
    recs = C.records()
    feats = {f["id"]: f for f in json.loads((C.R28 / "features.json").read_text())["records"]}
    val = json.loads((C.R28 / "feature_validation_heldout.json").read_text())
    rows = rows_from(recs, feats)
    # feature pass rule (PREREG28): kappa4 >= 0.60 and precision/recall >= 0.75 for the binary outcomes used
    pc = val["per_class"]
    feature_ok = (val["kappa4"] >= 0.60 and all(
        (pc[k]["precision"] or 0) >= 0.75 and (pc[k]["recall"] or 0) >= 0.75 for k in F.CLASSES if pc[k]["n_eye"] >= 5)
        and val["present"]["precision"] >= 0.75 and val["present"]["recall"] >= 0.75)
    out = dict(n_crops=len(recs), n_measured=len(rows), n_no_stem=len(recs) - len(rows), feature_ok=feature_ok,
               feature_validation=dict(kappa4=val["kappa4"], accuracy=val["accuracy"], n=val["n"], per_class=pc, present=val["present"], loops=val["loops"]))
    out["Q1"] = q1(rows)
    by_id = {r["id"]: r for r in recs}
    with mp.Pool(C.N_WORKERS) as pool:
        out["controls"] = {k: control(rows, by_id, k, pool) for k in ("context", "penmanship")}
        controls_ok = all(v["pass"] for v in out["controls"].values())
        out["controls_ok"] = controls_ok
        for r in rows:
            r["code"] = r["left"]
        out["tests"] = V101.tests(rows, "left", pool)
    out["verdicts"] = {let: V101.verdict(r, feature_ok, controls_ok) for let, r in out["tests"].items()}
    C.dump(C.R28 / "image_tests.json", out)
    print(json.dumps(out["verdicts"], indent=1))


if __name__ == "__main__":
    main()
