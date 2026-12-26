#!/usr/bin/env python3
"""Phase 4 (runs only if results11/verdict.json opens the gate).  ROLE HYPOTHESES ONLY:
nothing here assigns a meaning to any Voynich word and nothing is a decipherment.

Texts: voynich_running (all, Currier A, Currier B) and, as positive controls with no gold
labels, the round-10 Latin/Italian texts laid on the same line/page skeleton.  Each text
is compared with its own words-shuffled-inside-paragraph version (30 seeds).

  unit     held-out bits gained when the 'sentence' is the line vs the paragraph
  order    held-out bits gained under the SVO / SOV / VSO templates, the Latin and Italian
           gold flows, and a freely learned flow
  ladder   regime P on the longest paragraphs (>= LONG tokens; the flow is learned on the
           other paragraphs): gold-free read-outs at context = line, paragraph, page, all
  types    per-type slot posterior for the most frequent types
Usage: 08_voynich.py [n_seeds]"""
import json, sys, pathlib, itertools, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import linear_sum_assignment
from rolecons import blind, metrics, pipeline, runner, templates, voynich
from rolecons.metrics import summarize
from rolecons.paths import RESULTS
from rolecons.slots import K, SLOTS

N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
LONG = 60
RHO, BETA = 0.0, 0.1
verdict = json.load(open(RESULTS / "verdict.json"))
if not verdict["phase4_gate_open"]:
    sys.exit("Phase 3 did not pass: Phase 4 is not run.")
REGIMES = verdict["phase4_regimes"]
TEXTS = {"voynich": ("voynich_running", {}), "voynich_A": ("voynich_running", {"currier": "A"}),
         "voynich_B": ("voynich_running", {"currier": "B"}), "latin_bede": ("latin_bede", {}),
         "latin_caesar": ("latin_caesar", {}), "italian_dante": ("italian_dante", {}), "italian_prose": ("italian_prose", {})}
C = {k: voynich.load(nm, **kw) for k, (nm, kw) in TEXTS.items()}
FLOWS = {**{o: templates.template_theta(o, None, 0.0) for o in templates.POOLS},
         "latin_gold": templates.own_theta("la_proiel", 0.0), "italian_gold": templates.own_theta("it_isdt", 0.0), "free": None}
CTX = ["sent", "par", "doc", "corpus"]  # sent = line, doc = page


def text_for(name, cond, seed):
    return C[name] if cond == "real" else blind.shuffle_within(C[name], 500000 + seed)


def fit_job(j):
    name, seed, cond, unit, flow = j
    c = text_for(name, cond, seed)
    r = pipeline.heldout_gain(c, c[unit], RHO, BETA, seed, theta=FLOWS[flow], split_seed=seed)
    return {"text": name, "seed": seed, "cond": cond, "unit": unit, "flow": flow, "gain_bits": r["gain_bits"]}


def long_mask(c):
    return (np.bincount(c["par"])[c["par"]] >= LONG)


def ladder_job(j):
    name, seed, cond, unit = j
    c = text_for(name, cond, seed)
    lm = long_mask(c)
    pz, fl = pipeline.sub(c, lm), pipeline.sub(c, ~lm)
    us_p, b_p = blind.unit_arrays(pz[unit])
    us_f, b_f = blind.unit_arrays(fl[unit])
    A = pipeline.learn_flow(fl, us_f, b_f, RHO, BETA, seed)
    rec = {"text": name, "seed": seed, "cond": cond, "unit": unit, "runs": {}, "n_puzzle_tokens": int(lm.sum()),
           "n_puzzle_paragraphs": int(len(np.unique(pz["par"])))}
    flows = {"blind": A["theta"]} if "blind" in REGIMES else {}
    if "own" in REGIMES:
        flows.update({k: v for k, v in FLOWS.items() if v is not None})
    keep = {}
    for fname, th in flows.items():
        for ctx in CTX:
            if unit == "par" and ctx == "sent":
                continue
            f = pipeline.puzzle(pz, us_p, b_p, ctx, th, seed)
            pred = f["marg"].argmax(1).astype(np.int64)
            ent = metrics.entropy_bits(f["marg"])
            rec["runs"][f"{fname}|{ctx}"] = {"kappa": metrics.cross_window_kappa(pred, pz["w"], pz["par"]),
                                             "ent": float(ent.mean()), "cent": float(f["cent"].mean() / np.log(2))}
            if ctx == "par" and cond == "real" and unit == "sent":
                keep[fname] = f["marg"]
    if keep:
        # per-type posterior: mean of the paragraph-level marginals over the type's tokens
        out = {}
        for fname, marg in keep.items():
            tp = np.zeros((c["V"], K))
            np.add.at(tp, pz["w"], marg)
            out[fname] = tp
        rec["_type_post"] = out
        rec["_stageA_type"] = np.bincount(fl["w"] * K + A["z"], minlength=c["V"] * K).reshape(c["V"], K)
        rec["_theta"] = A["theta"]
    return rec


def align(ref, other):
    """Permutation p (other cluster -> ref cluster) maximising agreement of two type-by-cluster count tables."""
    conf = other.T @ ref
    r, cidx = linear_sum_assignment(-conf)
    p = np.zeros(K, dtype=int)
    p[r] = cidx
    return p


if __name__ == "__main__":
    t0 = time.time()
    names = list(C)
    fits = runner.pmap(fit_job, list(itertools.product(names, range(N_SEEDS), ["real", "shuffled"], ["sent", "par"], list(FLOWS))))
    lad = runner.pmap(ladder_job, list(itertools.product(names, range(N_SEEDS), ["real", "shuffled"], ["sent", "par"])))
    out = {"label": "ROLE HYPOTHESES ONLY - no meanings, no decipherment claim", "n_seeds": N_SEEDS, "long_paragraph_tokens": LONG,
           "regimes_run": REGIMES, "texts": {}}
    for name in names:
        T = {"tokens": int(len(C[name]["w"])), "fit": {}, "ladder": {}}
        for unit in ("sent", "par"):
            for flow in FLOWS:
                cell = {cond: summarize([r["gain_bits"] for r in fits if (r["text"], r["cond"], r["unit"], r["flow"]) == (name, cond, unit, flow)])
                        for cond in ("real", "shuffled")}
                sd = float(np.sqrt((cell["real"]["sd"] ** 2 + cell["shuffled"]["sd"] ** 2) / 2))
                cell["real_minus_shuffled_over_sd"] = (cell["real"]["mean"] - cell["shuffled"]["mean"]) / sd if sd else None
                T["fit"][f"{'line' if unit == 'sent' else 'paragraph'}|{flow}"] = cell
            recs = [r for r in lad if r["text"] == name and r["unit"] == unit]
            if recs:
                T["n_puzzle_tokens"], T["n_puzzle_paragraphs"] = recs[0]["n_puzzle_tokens"], recs[0]["n_puzzle_paragraphs"]
            for key in recs[0]["runs"] if recs else []:
                T["ladder"][f"{'line' if unit == 'sent' else 'paragraph'}-unit|{key}"] = {
                    cond: {m: summarize([r["runs"][key][m] for r in recs if r["cond"] == cond]) for m in ("kappa", "ent", "cent")}
                    for cond in ("real", "shuffled")}
        out["texts"][name] = T
    json.dump(out, open(RESULTS / "voynich_summary.json", "w"), indent=1)

    post = {"label": out["label"], "note": "Posterior over role slots per word type from paragraph-level puzzles on the longest paragraphs, "
            "pooled over tokens and seeds. 'blind' classes R1..R6 are anonymous placement classes (aligned across seeds); named slots exist only "
            "under a hypothesised flow and are conditional on it.", "texts": {}}
    for name in ("voynich", "voynich_A", "voynich_B"):
        recs = [r for r in lad if r["text"] == name and r["cond"] == "real" and r["unit"] == "sent" and "_type_post" in r]
        if not recs:
            continue
        c = C[name]
        inv = {i: wd for wd, i in c["vocab"].items()}
        cnt = np.bincount(c["w"], minlength=c["V"])
        top = np.argsort(-cnt, kind="stable")[:200]
        P = {}
        for fname in recs[0]["_type_post"]:
            acc, per_seed = np.zeros((c["V"], K)), []
            for r in recs:
                tp = r["_type_post"][fname]
                if fname == "blind":
                    tp = tp[:, np.argsort(align(recs[0]["_stageA_type"], r["_stageA_type"]))]
                acc += tp
                per_seed.append(tp.argmax(1))
            per_seed = np.array(per_seed)
            P[fname] = (acc, per_seed)
        types = []
        for t in top:
            e = {"type": inv[int(t)], "count": int(cnt[t]), "hypotheses": {}}
            for fname, (acc, per_seed) in P.items():
                n = acc[t].sum()
                if n == 0:
                    continue
                p = acc[t] / n
                names_k = [f"R{i + 1}" for i in range(K)] if fname == "blind" else SLOTS
                mode = int(p.argmax())
                e["hypotheses"][fname] = {"posterior": dict(zip(names_k, np.round(p, 4).tolist())), "top": names_k[mode],
                                          "entropy_bits": float(-(p[p > 0] * np.log2(p[p > 0])).sum()),
                                          "tokens_in_long_paragraphs": float(n / len(recs)),
                                          "seed_agreement": float((per_seed[:, t] == np.bincount(per_seed[:, t], minlength=K).argmax()).mean())}
            types.append(e)
        post["texts"][name] = {"types": types}
        if "blind" in P:
            th = recs[0]["_theta"]
            post["texts"][name]["blind_class_profile_seed0"] = {
                f"R{i + 1}": {"position": dict(zip(["first", "second", "middle", "penult", "last"], np.round(th["Pos"][:, i], 3).tolist()))}
                for i in range(K)}
    json.dump(post, open(RESULTS / "voynich_role_posteriors.json", "w"), indent=1)
    print("done", round(time.time() - t0), "s")
