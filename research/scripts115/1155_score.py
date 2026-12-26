#!/usr/bin/env python3
"""Round 115 step 6: score the by-eye gold set (T2) and the missed-symbol precision (T3).

Inputs: results115/gold_key.json + gold_labels.json (pass 1) [+ gold_labels_pass2.json],
        results115/spot_key.json + spot_labels.json.
Gold labels: an EVA unit in the glyph alphabet, 'not' (no glyph / not one glyph here) or 'unclear'.
Spot labels: 'y' / 'n' / 'u'.  For a1 / a2 spots y = a glyph-like mark that no ZL unit window (blue) covers;
for r spots y = the red ZL unit window holds no glyph ink.
Output: results115/gold_eval.json
"""
import collections
import json
import math
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def kappa(a, b):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def main():
    key = {str(x["n"]): x for x in json.loads((L.RES / "gold_key.json").read_text())["items"]}
    hand_of_line = {}
    for r in L.read_jsonl_gz(L.INST112):
        hand_of_line[r["line"]] = str(r.get("hand") or "?")
    lab = json.loads((L.RES / "gold_labels.json").read_text())["labels"]
    rows = [(key[n], v) for n, v in lab.items() if n in key]
    glyph = [(k, v) for k, v in rows if v not in ("not", "unclear")]
    notg = [(k, v) for k, v in rows if v == "not"]
    unclear = [k for k, v in rows if v == "unclear"]
    ink_ok = sum(1 for k, v in glyph if k["t"] == v)
    zl_ok = sum(1 for k, v in glyph if k["zl"] == v)
    rf_ok = sum(1 for k, v in glyph if k["rf"] == v)
    v1_ok = sum(1 for k, v in glyph if k["v101"] == v)
    by = collections.defaultdict(lambda: [0, 0])
    for k, v in glyph:
        for dim in (("src", k["src"]), ("hand", k["hand"]),
                    ("conf", "<0.5" if k["conf"] < 0.5 else "0.5-0.9" if k["conf"] < 0.9 else ">=0.9"),
                    ("flag", ",".join(sorted(set(k.get("f") or []) - {"low"})) or "none")):
            by[dim][0] += k["t"] == v
            by[dim][1] += 1
    conf_bins = collections.defaultdict(lambda: [0, 0, 0.0])
    for k, v in glyph:
        b = min(9, int(k["conf"] * 10))
        conf_bins[b][0] += k["t"] == v
        conf_bins[b][1] += 1
        conf_bins[b][2] += k["conf"]
    confusion = collections.Counter((v, k["t"]) for k, v in glyph if k["t"] != v)
    out = dict(
        n_labelled=len(rows), n_glyph=len(glyph), n_not_glyph=len(notg), n_unclear=len(unclear),
        ink_accuracy=round(ink_ok / max(1, len(glyph)), 3), ink_ci=wilson(ink_ok, len(glyph)),
        zl_accuracy=round(zl_ok / max(1, len(glyph)), 3), zl_ci=wilson(zl_ok, len(glyph)),
        rf1b_accuracy=round(rf_ok / max(1, len(glyph)), 3), v101_accuracy=round(v1_ok / max(1, len(glyph)), 3),
        not_glyph_by_src=dict(collections.Counter(k["src"] for k, _ in notg)),
        by={f"{a}={b}": dict(acc=round(x[0] / x[1], 3), n=x[1], ci=wilson(x[0], x[1])) for (a, b), x in sorted(by.items())},
        calibration=[dict(bin=f"{b / 10:.1f}-{(b + 1) / 10:.1f}", n=x[1], mean_conf=round(x[2] / x[1], 3),
                          acc=round(x[0] / x[1], 3)) for b, x in sorted(conf_bins.items())],
        top_confusions=[[f"eye {a} / ink {b}", n] for (a, b), n in confusion.most_common(15)])
    p2f = L.RES / "gold_labels_pass2.json"
    if p2f.exists():
        p2 = json.loads(p2f.read_text())["labels"]
        both = [n for n in p2 if n in lab]
        out["pass2"] = dict(n=len(both), kappa=kappa([lab[n] for n in both], [p2[n] for n in both]),
                            agree=round(sum(lab[n] == p2[n] for n in both) / max(1, len(both)), 3))
    # design weights: the sample is stratified (hand x confidence tercile x flagged), so each stratum is weighted by
    # its population / its sampled count to give book-wide estimates
    pop = collections.Counter()
    for ln in L.read_jsonl_gz(L.DATA / "ink_transcription" / "ink115.jsonl.gz"):
        hd = hand_of_line.get(ln["line"], "?")
        for g in ln["glyphs"]:
            if g["t"] == " ":
                continue
            terc = 0 if g["conf"] < 0.5 else 1 if g["conf"] < 0.9 else 2
            pop[(hd, terc, bool(set(g.get("f") or []) - {"low"}))] += 1
    def stratum(k):
        terc = 0 if k["conf"] < 0.5 else 1 if k["conf"] < 0.9 else 2
        return (k["hand"], terc, bool(set(k.get("f") or []) - {"low"}))
    samp = collections.Counter(stratum(k) for k, _ in rows)
    wsum = collections.Counter()
    for k, v in rows:
        w = pop[stratum(k)] / samp[stratum(k)]
        wsum["all"] += w
        wsum["one_glyph"] += w * (v not in ("not", "unclear"))
        wsum["not"] += w * (v == "not")
        wsum["unclear"] += w * (v == "unclear")
        if v not in ("not", "unclear"):
            wsum["ink_ok"] += w * (k["t"] == v)
            wsum["zl_ok"] += w * (k["zl"] == v)
        wsum["ink_ok_of_all"] += w * (k["t"] == v)
    out["weighted"] = dict(
        note="design-weighted book-wide estimates (stratum population / sampled count)",
        share_box_holds_one_glyph=round(wsum["one_glyph"] / wsum["all"], 3),
        share_not_one_glyph=round(wsum["not"] / wsum["all"], 3), share_unclear=round(wsum["unclear"] / wsum["all"], 3),
        ink_accuracy_given_one_glyph=round(wsum["ink_ok"] / max(1e-9, wsum["one_glyph"]), 3),
        zl_accuracy_given_one_glyph=round(wsum["zl_ok"] / max(1e-9, wsum["one_glyph"]), 3),
        ink_right_glyph_in_right_place=round(wsum["ink_ok_of_all"] / wsum["all"], 3))
    out["strata_population"] = {"|".join(map(str, k)): v for k, v in sorted(pop.items())}
    out["strata_sampled"] = {"|".join(map(str, k)): v for k, v in sorted(samp.items())}
    # spots
    if not (L.RES / "spot_labels.json").exists():
        L.dump(L.RES / "gold_eval.json", out, indent=1)
        print(json.dumps(out, indent=1)[:3500])
        return
    sk = {str(x["n"]): x for x in json.loads((L.RES / "spot_key.json").read_text())["items"]}
    sl = json.loads((L.RES / "spot_labels.json").read_text())["labels"]
    per = collections.defaultdict(collections.Counter)
    for n, v in sl.items():
        if n in sk:
            per[sk[n]["cls"]][v] += 1
            per["all a1/a2" if sk[n]["cls"] != "r" else "r (reverse)"][v] += 1
    out["spots"] = {c: dict(y=x["y"], n=x["n"], u=x["u"], judged=x["y"] + x["n"],
                            precision=round(x["y"] / max(1, x["y"] + x["n"]), 3), ci=wilson(x["y"], x["y"] + x["n"]),
                            precision_unclear_as_no=round(x["y"] / max(1, sum(x.values())), 3))
                    for c, x in sorted(per.items())}
    out["n_spots_labelled"] = sum(1 for n in sl if n in sk)
    L.dump(L.RES / "gold_eval.json", out, indent=1)
    print(json.dumps(out, indent=1)[:3000])


if __name__ == "__main__":
    main()
