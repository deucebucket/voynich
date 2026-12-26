#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""The SELF (1st-person) slot on known languages: can placement alone find the word for
"I"?  (Owner: [project hypothesis, see Research Questions in the ledger])

For each language with gold 1st-person pronouns, 30 seeds, flow = the language's own gold
flow from separate documents (the most favourable case), three decoders:
  par     paragraph puzzles, no lexicon          (regime P)
  corpus  one puzzle over the whole eval text    (regime P)
  lex     whole text with a learned lexicon      (clamped flow + global emissions)
Reported per decoder: token precision / recall of SELF, OTHER and ACTION, and where the
true 1st-person word types rank when all types (count >= MIN_COUNT) are sorted by their
SELF posterior (pooled over seeds).  AUC = chance that a true SELF type outranks a non-SELF
type (0.5 = no information).
-> results11/self_slot_known.json     Usage: 10_self_slot.py [n_seeds]"""
import json, sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, pipeline, runner, templates
from rolecons.metrics import summarize
from rolecons.paths import RESULTS
from rolecons.slots import K, SELF, OTHER, ACTION, SLOTS

N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
LANGS = ["la_proiel", "la_ittb", "it_isdt", "it_old", "en_ewt", "hi_hdtb", "ga_idt", "ar_padt"]
MIN_COUNT = 5
hyper = json.load(open(RESULTS / "hyper.json"))
EV = {n: blind.load(n, "eval") for n in LANGS}
TH = {n: templates.own_theta(n, hyper[n]["own_rho"]) for n in LANGS}


def job(j):
    name, seed = j
    c = EV[name]
    us, b = blind.units(c, "sent")
    out = {}
    for dec in ("par", "corpus", "lex"):
        if dec == "lex":
            f = pipeline.learn_flow(c, us, b, TH[name]["rho"], hyper[name]["blind_beta"], seed, theta=TH[name])
        else:
            f = pipeline.puzzle(c, us, b, dec, TH[name], seed)
        tp = np.zeros((c["V"], K))
        np.add.at(tp, c["w"], f["marg"])
        out[dec] = (f["marg"].argmax(1), tp)
    return name, seed, out


def pr(pred, gold, k):
    tp = ((pred == k) & (gold == k)).sum()
    return (float(tp / max(1, (pred == k).sum())), float(tp / max(1, (gold == k).sum())))


if __name__ == "__main__":
    res = runner.pmap(job, list(itertools.product(LANGS, range(N_SEEDS))))
    out = {"n_seeds": N_SEEDS, "min_count": MIN_COUNT, "languages": {}}
    for name in LANGS:
        c = EV[name]
        gold = c["slot"]
        inv = {i: w for w, i in c["vocab"].items()}
        cnt = np.bincount(c["w"], minlength=c["V"])
        gs = np.zeros((c["V"], K + 1))
        np.add.at(gs, (c["w"], np.where(gold < 0, K, gold)), 1)
        maj = gs.argmax(1)
        elig = np.flatnonzero(cnt >= MIN_COUNT)
        L = {"self_token_share": float((gold == SELF).mean()), "eligible_types": int(len(elig)),
             "true_self_types": [inv[int(t)] for t in elig if maj[t] == SELF], "decoders": {}}
        for dec in ("par", "corpus", "lex"):
            runs = [o[dec] for n, s, o in res if n == name]
            D = {}
            for k, nm in ((SELF, "SELF"), (OTHER, "OTHER"), (ACTION, "ACTION")):
                prs = [pr(p, gold, k) for p, _ in runs]
                D[nm] = {"precision": summarize([x[0] for x in prs]), "recall": summarize([x[1] for x in prs])}
            pooled = sum(tp for _, tp in runs)
            post = pooled[elig] / pooled[elig].sum(1, keepdims=True)
            order = elig[np.argsort(-post[:, SELF], kind="stable")]
            rank = {int(t): i + 1 for i, t in enumerate(order)}
            true = [int(t) for t in elig if maj[t] == SELF]
            ranks = sorted(rank[t] for t in true)
            if true and len(true) < len(elig):
                sc = dict(zip(elig.tolist(), post[:, SELF]))
                neg = [sc[t] for t in elig.tolist() if t not in set(true)]
                auc = float(np.mean([(np.array(neg) < sc[t]).mean() + 0.5 * (np.array(neg) == sc[t]).mean() for t in true]))
            else:
                auc = None
            D["self_type_ranks"] = {inv[t]: rank[t] for t in true}
            D["self_type_best_rank"] = ranks[0] if ranks else None
            D["self_type_median_rank"] = float(np.median(ranks)) if ranks else None
            D["self_type_auc"] = auc
            D["top10_by_self_posterior"] = [{"type": inv[int(t)], "count": int(cnt[t]), "self_posterior": float(post[list(elig).index(t), SELF]),
                                             "gold_majority": (SLOTS + ["MISC"])[maj[t]]} for t in order[:10]]
            L["decoders"][dec] = D
        out["languages"][name] = L
        d = L["decoders"]
        print(name, "true SELF types", L["true_self_types"], "| of", L["eligible_types"], "|",
              {k: (round(v["SELF"]["precision"]["mean"], 3), round(v["SELF"]["recall"]["mean"], 3), v["self_type_best_rank"], v["self_type_auc"] and round(v["self_type_auc"], 2)) for k, v in d.items()}, flush=True)
    json.dump(out, open(RESULTS / "self_slot_known.json", "w"), indent=1, ensure_ascii=False)
