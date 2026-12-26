#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Proposal Z stages 3-5: G3 page-completion controls (Latin Bede,
Italian Dante), the EVAL page-completion scoring (Voynich FIT baseline
vs frozen M5c vs NC-STRUCT-NULL), and the GENERATOR_VIABLE gates.

Protocol locked in PREREG_Z_WAVE6A.md: fixed interpolated trigram
scorer (weights 0.6/0.3/0.1, add-alpha 0.1, vocabulary = FIT types +
UNK). Each candidate is scored by training the scorer on the
candidate's own corpus and scoring the held-out pages' final 30% of
tokens, conditioned on the page's first 70%. Per-page mean log
probability per tail token; paired sign-flip permutation tests.

Subcommands: gen_m5c / g3 / eval.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import code_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import importlib.util
import json
import pathlib
import random
import sys
import time

import numpy as np

BASE = code_root()
for d in ("scripts107", "scripts144", "scripts150", "scripts154", "scripts165", "scripts163", "scripts168", "scripts119", "scripts157"):
    sys.path.insert(0, str(BASE / d))

import lib107 as L107  # noqa: E402

OUT = BASE / "results_z"
SEED = 170100
ALPHA = 0.1
W3, W2, W1 = 0.6, 0.3, 0.1
BOS = "<BOS>"
UNK = "<UNK>"

M5C_KW = dict(medial_order=True, open_stem=True, register=True,
              beta_inner=0.62, p_twin=0.12, lam_phrase=1.0, p_colloc=0.08,
              copy_p=0.075, p_lab_share=0.12, theta=20, d=0.6, p_open=0.3,
              q_reg=0.25, s_spell=0.6, q_l=0.5)


# ------------------------------------------------------------------ scorer
class Scorer:
    def __init__(self, train_words, vocab):
        self.vocab = vocab
        self.V = len(vocab) + 1  # + UNK
        seq = [BOS, BOS] + [self._m(w) for w in train_words]
        self.c1 = collections.Counter(seq)
        self.c2 = collections.Counter(zip(seq, seq[1:]))
        self.c3 = collections.Counter(zip(seq, seq[1:], seq[2:]))
        self.N = len(seq)

    def _m(self, w):
        return w if w in self.vocab else UNK

    def logp(self, w, a, b):
        w, a, b = self._m(w), self._m(a), self._m(b)
        V, al = self.V, ALPHA
        p1 = (self.c1.get(w, 0) + al) / (self.N + al * V)
        p2 = (self.c2.get((a, w), 0) + al) / (self.c1.get(a, 0) + al * V)
        p3 = (self.c3.get((b, a, w), 0) + al) / (self.c2.get((b, a), 0) + al * V)
        return float(np.log(W3 * p3 + W2 * p2 + W1 * p1))

    def score_page(self, words):
        n = len(words)
        n_ctx = int(0.7 * n)
        seq = [BOS, BOS] + list(words)
        tot, cnt = 0.0, 0
        for i in range(n_ctx, n):
            j = i + 2  # position in padded seq
            tot += self.logp(seq[j], seq[j - 1], seq[j - 2])
            cnt += 1
        return tot / cnt if cnt else float("nan")


def page_scores(scorer, pages):
    out = {}
    for pg, words in pages:
        if len(words) >= 10 and len(words) - int(0.7 * len(words)) >= 2:
            out[pg] = scorer.score_page(words)
    return out


def signflip_p(diffs, n_perm=10000, seed=SEED + 777):
    d = np.asarray(diffs, dtype=float)
    d = d[np.isfinite(d)]
    if len(d) < 5:
        return float("nan"), float("nan"), int(len(d))
    obs = float(d.mean())
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(n_perm, len(d)))
    perm = np.abs((signs * d).mean(axis=1))
    p = (1 + int((perm >= abs(obs)).sum())) / (1 + n_perm)
    return obs, p, int(len(d))


def holm(pvals):
    order = np.argsort(pvals)
    adj = np.empty(len(pvals))
    m = len(pvals)
    run = 0.0
    for rank, ix in enumerate(order):
        run = max(run, (m - rank) * pvals[ix])
        adj[ix] = min(1.0, run)
    return adj


# ------------------------------------------------------------------ stages
def stage_gen_m5c():
    spec = importlib.util.spec_from_file_location(
        "m5", str(BASE / "scripts157" / "1571_m5_open_stem_barcode.py"))
    m5 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m5)
    T5 = m5.build_fit_m5_tables()
    rr, ll = m5.gen_m5(SEED + 500, "fit", T5, **M5C_KW)
    words = ["".join(t["u"]) for t in rr]
    (OUT / "m5c_corpus_words.json").write_text(json.dumps(words))
    print(f"m5c corpus: {len(words)} tokens; battery...", flush=True)
    bat = L107.battery(rr, ll)
    (OUT / "m5c_battery.json").write_text(json.dumps(bat, indent=1))
    print("m5c battery written")


def _pseudo_pages(words, size=220):
    return [(f"p{i}", words[i:i + size]) for i in range(0, len(words) - size + 1, size)]


def stage_g3():
    results = {}
    for name in ("latin_bede", "italian_dante"):
        words = ["".join(u) for u in L107.bede_words(name)]
        pages = _pseudo_pages(words)
        half = len(pages) // 2
        fit_pages, eval_pages = pages[:half], pages[half:]
        fit_words = [w for _, ws in fit_pages for w in ws]
        vocab = set(fit_words)
        real = Scorer(fit_words, vocab)
        real_scores = page_scores(real, eval_pages)
        seed_rows, passes = [], 0
        for s in range(30):
            rng = random.Random(SEED + 1000 + s)
            shuf = []
            for _, ws in fit_pages:
                c = list(ws)
                rng.shuffle(c)
                shuf.extend(c)
            sh = Scorer(shuf, vocab)
            sh_scores = page_scores(sh, eval_pages)
            keys = sorted(set(real_scores) & set(sh_scores))
            diffs = [real_scores[k] - sh_scores[k] for k in keys]
            obs, p, n = signflip_p(diffs, n_perm=2000, seed=SEED + 2000 + s)
            ok = bool(obs > 0 and p < 0.01)
            passes += ok
            seed_rows.append({"seed": SEED + 1000 + s, "mean_diff": obs, "p": p, "n_pages": n, "pass": ok})
        results[name] = {"n_pages_eval": len(eval_pages), "seeds_passing": passes,
                         "gate_pass": passes == 30, "seeds": seed_rows}
        print(f"G3 {name}: {passes}/30 seeds pass", flush=True)
    (OUT / "g3_controls.json").write_text(json.dumps(results, indent=1))
    print("G3 overall:", all(r["gate_pass"] for r in results.values()))


def _spec_band():
    lo, hi = {}, {}
    spec = ("sp_ed1_lex1", "sp_lex_tail", "sp_ed1_tail", "pd_ed1_across")
    vals = {m: [] for m in spec}
    for fn in ("splits_A.json", "splits_B.json"):
        rows = json.loads((BASE / "results168" / "work" / fn).read_text())
        for r in rows:
            if r["half"] == "fit":
                for m in spec:
                    v = r["battery"].get(m)
                    if isinstance(v, (int, float)) and v == v:
                        vals[m].append(float(v))
    for m in spec:
        a = np.array(vals[m])
        lo[m], hi[m] = float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))
    return lo, hi


def stage_eval():
    import z2c_null as ZN
    fr, _ = L107.half("fit")
    er, _ = L107.half("eval")
    fit_words = ["".join(t["u"]) for t in fr]
    vocab = set(fit_words)
    pages_by = collections.defaultdict(list)
    order = []
    for t in er:
        if t["pg"] not in pages_by:
            order.append(t["pg"])
        pages_by[t["pg"]].append("".join(t["u"]))
    eval_pages = [(pg, pages_by[pg]) for pg in order]

    scorers = {"baseline_fit": Scorer(fit_words, vocab)}
    m5c_words = json.loads((OUT / "m5c_corpus_words.json").read_text())
    scorers["m5c"] = Scorer(m5c_words, vocab)
    null_ok = False
    null_words = None
    ver_path = OUT / "null_verification_v3.json"
    if ver_path.exists():
        null_ok = bool(json.loads(ver_path.read_text())["all_within_tol"])
    if (OUT / "null_corpus_words.json").exists():
        null_words = json.loads((OUT / "null_corpus_words.json").read_text())
        scorers["null"] = Scorer(null_words, vocab)
    scores = {k: page_scores(s, eval_pages) for k, s in scorers.items()}

    def compare(a, b, n_perm=10000):
        keys = sorted(set(scores[a]) & set(scores[b]))
        diffs = [scores[a][k] - scores[b][k] for k in keys]
        obs, p, n = signflip_p(diffs, n_perm=n_perm)
        return {"mean_diff": obs, "p": p, "n_pages": n}

    comp = {"m5c_vs_baseline": compare("m5c", "baseline_fit")}
    if "null" in scorers:
        comp["m5c_vs_null"] = compare("m5c", "null")
        comp["null_vs_baseline"] = compare("null", "baseline_fit")
        ps = [comp["m5c_vs_baseline"]["p"], comp["m5c_vs_null"]["p"]]
        adj = holm(ps)
        comp["m5c_vs_baseline"]["p_holm"] = float(adj[0])
        comp["m5c_vs_null"]["p_holm"] = float(adj[1])
    else:
        comp["m5c_vs_baseline"]["p_holm"] = comp["m5c_vs_baseline"]["p"]

    # M5c distance + divergence gates
    ref = json.loads((BASE / "results107" / "voynich_ref.json").read_text())
    target = ref["eval"]
    sd2 = json.loads((BASE / "results168" / "controls_168.json").read_text())["sd_half_v2"]
    bat = json.loads((OUT / "m5c_battery.json").read_text())
    z = L107.zvec(bat, target, sd2)
    cons = L107.constraints_met(z)
    n_cons = int(sum(cons.values()))
    sb_m5c = ZN.slot_balance(m5c_words)
    sbj = json.loads((OUT / "split_sb.json").read_text())
    s1 = float(np.mean([abs(z["h2"]), abs(z["F1"]), abs(z["cpl"]),
                        abs((sb_m5c - sbj["target_sb"]) / sbj["sd_sb"])]))
    lo, hi = _spec_band()
    spec_ok = {m: bool(lo[m] <= bat[m] <= hi[m]) for m in lo}
    g1 = json.loads((OUT / "g5a_g1_g2.json").read_text())["G1_PC_OWN_HALF_V2"]
    dist_gate = bool(n_cons >= 12 and s1 <= g1["S1_p95"])
    div_gate = bool(all(spec_ok.values()))
    completion_gate = bool(comp["m5c_vs_baseline"]["mean_diff"] > 0
                           and comp["m5c_vs_baseline"]["p_holm"] < 0.01
                           and ("m5c_vs_null" not in comp
                                or (comp["m5c_vs_null"]["mean_diff"] > 0
                                    and comp["m5c_vs_null"]["p_holm"] < 0.01)))
    viable = bool(completion_gate and dist_gate and div_gate)
    beats_null = bool("m5c_vs_null" in comp and comp["m5c_vs_null"]["mean_diff"] > 0
                      and comp["m5c_vs_null"]["p_holm"] < 0.01)
    out = {"comparisons": comp, "null_calibrated": null_ok,
           "m5c_distance": {"constraints_met": n_cons, "per_constraint": cons,
                            "S1": s1, "S1_p95_ownhalf": g1["S1_p95"], "slot_balance": sb_m5c,
                            "gate": dist_gate},
           "m5c_divergence": {"spec_band": {m: [lo[m], hi[m]] for m in lo},
                              "m5c_values": {m: bat[m] for m in lo}, "per_metric": spec_ok,
                              "gate": div_gate},
           "completion_gate": completion_gate, "m5c_beats_null": beats_null,
           "GENERATOR_VIABLE": viable,
           "verdict": ("GENERATOR_VIABLE" if viable else
                       ("NULL_OR_PROVISIONAL" if not beats_null else "NOT_VIABLE_OTHER_GATE"))}
    (OUT / "eval_completion.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("completion_gate", "m5c_beats_null", "GENERATOR_VIABLE", "verdict")}, indent=1))
    print("comparisons:", json.dumps(comp, indent=1))
    print("distance:", json.dumps(out["m5c_distance"], indent=1)[:600])
    print("divergence gate:", div_gate, spec_ok)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "eval"
    {"gen_m5c": stage_gen_m5c, "g3": stage_g3, "eval": stage_eval}[stage]()
