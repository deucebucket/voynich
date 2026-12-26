#!/usr/bin/env python3
"""Round 112, EXPLORATORY (post-validation, not preregistered): where the CLEAN flag holds up.

Uses the adjudicated truth of 1126_evaluate.py.  Reports (1) the design-weighted estimate of the share of the book's
instances that are truly clean single glyphs, overall and by hand; (2) CLEAN-stratum precision split by trace
version, alignment posterior, clean confidence, and line status - small n, Wilson CIs, labelled exploratory.
-> results112/validation/exploratory.json
"""
import collections
import importlib.util
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib112 as L  # noqa: E402

spec = importlib.util.spec_from_file_location("ev", L.BASE / "scripts112" / "1126_evaluate.py")
EV = importlib.util.module_from_spec(spec)
spec.loader.exec_module(EV)
V = L.RES / "validation"


def main():
    sample = {s["vid"]: s for s in json.loads((V / "sample.json").read_text())["items"]}
    key = json.loads((V / "key.json").read_text())["items"]
    frozen = json.loads((V / "frozen.json").read_text())
    A, B, C = EV.read(V / "labels_A.jsonl"), EV.read(V / "labels_B.jsonl"), EV.read(V / "labels_C.jsonl")
    truth = {}
    for i in A:
        if A[i]["flags"] != B[i]["flags"] or A[i]["primary"] != B[i]["primary"]:
            truth[i] = C.get(i, dict(flags={"AMBIGUOUS"}, primary="AMBIGUOUS"))
        else:
            truth[i] = A[i]
    recs = {r["id"]: r for r in L.read_jsonl_gz(L.DATA / "glyph_instances.jsonl.gz") if r["id"] in {s["id"] for s in sample.values()}}
    strata = collections.Counter(key[i]["stratum"] for i in truth)
    w = {i: frozen["available"][key[i]["stratum"]] / strata[key[i]["stratum"]] for i in truth}
    clean_t = {i: truth[i]["flags"] == {"CLEAN"} for i in truth}
    out = {}
    tot = sum(w.values())
    out["book_truly_clean_share_est"] = round(sum(w[i] for i in truth if clean_t[i]) / tot, 4)
    byh = collections.defaultdict(lambda: [0.0, 0.0])
    for i in truth:
        h = sample[i]["hand"]
        byh[h][0] += w[i] * clean_t[i]; byh[h][1] += w[i]
    out["book_truly_clean_share_by_hand_est"] = {h: dict(share=round(a / b, 4), n_items=sum(1 for i in truth if sample[i]["hand"] == h))
                                                 for h, (a, b) in sorted(byh.items())}
    cl = [i for i in truth if key[i]["stratum"] == "CLEAN"]

    def split(name, fn):
        g = collections.defaultdict(list)
        for i in cl:
            g[fn(i)].append(clean_t[i])
        out[f"clean_precision_by_{name}"] = {str(k): dict(n=len(v), p=round(sum(v) / len(v), 4), wilson=EV.wilson(sum(v), len(v)))
                                             for k, v in sorted(g.items(), key=lambda kv: str(kv[0]))}
    split("trace", lambda i: key[i]["trace"])
    split("posterior", lambda i: "post>=0.95" if recs[sample[i]["id"]]["post"] >= 0.95 else "post<0.95")
    split("own_len_vs_median", lambda i: "0.7-1.5x median" if 0.7 <= recs[sample[i]["id"]]["metrics"]["own_len"] / max(recs[sample[i]["id"]]["metrics"]["med_len"], 1e-6) <= 1.5 else "outside")
    split("hand", lambda i: sample[i]["hand"])
    # truth reasons for the not-clean CLEAN items
    out["clean_stratum_truth_flags"] = dict(collections.Counter(f for i in cl if not clean_t[i] for f in truth[i]["flags"]))
    L.dump(V / "exploratory.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
