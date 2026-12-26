#!/usr/bin/env python3
"""Round 38 positive/negative control: Celsus De medicina, weight-word runs -> one marker (℔).
T1-T3 analogues through the same code as the Voynich run.  -> results38/controls_celsus.json"""
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common38 as C  # noqa: E402


def run_target(toks, target, other):
    is_t = lambda t: t["w"] == target
    cls = lambda t: "A" if t["w"] == target else ("B" if t["w"] == other else None)
    rec = [t for t in toks if t["se"] == "recipe"]
    return {
        "T1": C.t1(toks, lambda t: int(is_t(t)), lambda t: t["se"] == "recipe", lambda t: True),
        "T2": C.t2(rec, cls, {"num": C.c_num, "ing": lambda t: t["w"] in C.INGREDIENTS}),
        "T3": C.t3(rec, is_t, lambda t: t["w"] in C.INGREDIENTS),
        "T3_w1": C.t3(rec, is_t, lambda t: t["w"] in C.INGREDIENTS, window=1),
    }


def main():
    toks = C.celsus_marked()
    neg, m, cand = C.neg_word(toks)
    n = len(toks)
    print("tokens", n, "marker runs", m, "negative word", neg, cand)
    rec = [t for t in toks if t["se"] == "recipe"]
    out = {"tokens": n, "tokens_recipe": len(rec), "chapters": len({t["pg"] for t in toks}),
           "recipe_chapters": len({t["pg"] for t in rec}), "marker_count": m,
           "marker_per_1000": 1000 * m / n, "negative_word": neg, "negative_candidates": cand,
           "n_num_tokens_recipe": sum(C.c_num(t) for t in rec),
           "n_ing_tokens_recipe": sum(t["w"] in C.INGREDIENTS for t in rec),
           "positive": run_target(toks, C.MARK, neg),
           "negative": run_target(toks, neg, C.MARK)}
    # requirement check (prereg)
    P, N = out["positive"], out["negative"]
    out["requirements"] = {
        "pos_T1_pass": P["T1"]["p"] < C.ALPHA, "pos_T2_pass": P["T2"]["pass"],
        "pos_T3_pass": P["T3"]["p"] < C.ALPHA, "neg_T1_fail": N["T1"]["p"] >= C.ALPHA,
        "neg_T2_shuffle_pass_any": any(v["shuffle"]["p"] < C.ALPHA for v in N["T2"]["features"].values()),
        "neg_T3_pass": N["T3"]["p"] < C.ALPHA}
    C.dump("controls_celsus.json", out)
    import json
    print(json.dumps(out["requirements"], indent=1))
    for k in ("positive", "negative"):
        r = out[k]
        print(k, "T1 rate %.1f vs %.1f p=%.4g" % (r["T1"]["rate_pharma"], r["T1"]["rate_other"], r["T1"]["p"]))
        for f, v in r["T2"]["features"].items():
            print("  T2", f, "A %.3f (L %.3f R %.3f) null %.3f p=%.4g | B %s vsB p=%s" % (
                v["A_either"], v["A_left"], v["A_right"], v["shuffle"]["null_mean"], v["shuffle"]["p"],
                v["B_either"], v.get("vs_B", {}).get("p")))
        print("  T3 share %.3f null %.3f p=%.4g" % (r["T3"]["share"], r["T3"]["null_mean"], r["T3"]["p"]))


if __name__ == "__main__":
    main()
