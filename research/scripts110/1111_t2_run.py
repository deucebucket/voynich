#!/usr/bin/env python3
"""Round 110 T2: round-93e Version B with planted real amounts (prereg scripts110/PREREG110_FOLLOWUPS.md, T2; #438).

Instrument: the four text signatures of scripts93/938_numbers.py::t93e (word_stats, top3, adjacent_mi and
lib93.summarize imported; 1,999 draws; Holm over the 4), amount-like rule verdict_93e (imported).
Order: (1) text controls (round 93's, 199 draws), (2) planted positive controls (ROM, ARA, ABBR, MIX at rates 1.0
[gate], 0.5, 0.25; 30 seeds each) on corpus 10b, the same at rate 1.0 on the Bede-on-skeleton control, negative
control (Voynich body words of the same length, 30 seeds), gates written to results110/t2_controls.json, then
(3) the Voynich signatures.  Checkpoints: results110/work/t2_runs.jsonl.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, time, pathlib, importlib.util, collections
import multiprocessing as mp
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts93"))
sys.path.insert(0, str(BASE / "scripts37"))
_spec = importlib.util.spec_from_file_location("n938", BASE / "scripts93" / "938_numbers.py")
N938 = importlib.util.module_from_spec(_spec)
sys.modules["n938"] = N938
_spec.loader.exec_module(N938)
C, T = N938.C, N938.T
RES = BASE / "results110"
WORK = RES / "work"
WORK.mkdir(parents=True, exist_ok=True)
CK = WORK / "t2_runs.jsonl"
NP, SP, NSEED = 1999, 199, 30
FAMS = ["ROM", "ARA", "ABBR", "MIX"]
RATES = [1.0, 0.5, 0.25]
KEYS = ["B_S5a", "B_S5b", "B_S4", "B_S3"]
G = {}


# ------------------------------------------------------------------ bases
def base_voynich():
    rows = json.load(open(BASE / "results93" / "catalogue.json"))["rows"]
    toks = C.L.load_corpus("voynich_running", version="10b")
    return make_base(toks, [dict(par=r["par"], page=r["page"], units=tuple(r["units"]), opener_i=r["opener_i"]) for r in rows])


def base_bede():
    import sim37
    ft = C.L.load_full_text("latin_bede")
    ct = sim37.lay([list(w) for line in ft for w in line["w"]][:len(sim37.skeleton())])
    firsts = collections.OrderedDict()
    for t in ct:
        firsts.setdefault(t["par"], dict(par=t["par"], page=t["pg"], units=tuple(C.split_units(t["u"])), opener_i=None))
    return make_base(ct, list(firsts.values()))


def make_base(toks, rows):
    page_words = collections.defaultdict(list)
    first_idx = {}
    body_fl, body_l, body_by_g, body_tok = (collections.defaultdict(list) for _ in range(4))
    seen = set()
    for t in toks:
        u = tuple(C.split_units(t["u"]))
        if t["par"] not in seen:
            first_idx[t["par"]] = (t["pg"], len(page_words[t["pg"]]))
        page_words[t["pg"]].append(u)
        if t["par"] in seen and u:
            body_fl[(u[0], len(u))].append(u)
            body_l[len(u)].append(u)
            body_tok[len(u)].append((t["par"], u))
            if u[0] in C.GALLOWS:
                body_by_g[(u[0], len(u))].append(u)
        seen.add(t["par"])
    return dict(rows=rows, page_words=dict(page_words), first_idx=first_idx, body_fl=dict(body_fl), body_l=dict(body_l),
                body_by_g=dict(body_by_g), body_tok=dict(body_tok))


# ------------------------------------------------------------------ signatures (round-93 statistics)
def signatures(W, pages, page_words, s4rows, s4pool, rng):
    """W: opener unit tuples; pages: their pages; s4rows: unit tuples for B-S4/B-S3; s4pool(u) -> list of pool words."""
    obs = N938.word_stats(W)
    nh, nt = [], []
    pw = [page_words[p] for p in pages]
    for _ in range(NP):
        sim = [x[rng.integers(len(x))] for x in pw]
        s = N938.word_stats(sim)
        nh.append(s["hapax"])
        nt.append(s["top5"])
    res = dict(B_S5a=T.summarize(obs["hapax"], nh, two_sided=True), B_S5b=T.summarize(obs["top5"], nt, two_sided=True))
    pools = [s4pool(u) for u in s4rows]
    last = [u[-1] for u in s4rows]
    nul = []
    for _ in range(NP):
        nul.append(N938.top3([pl[rng.integers(len(pl))][-1] for pl in pools]))
    res["B_S4"] = T.summarize(N938.top3(last), nul)
    o = N938.adjacent_mi(list(s4rows))
    nul = []
    for _ in range(NP):
        nul.append(N938.adjacent_mi([pl[rng.integers(len(pl))] for pl in pools]))
    res["B_S3"] = T.summarize(-o, [-x for x in nul])
    rej, adj = C.holm([res[k]["p"] for k in KEYS])
    for k, p, r_ in zip(KEYS, adj, rej):
        res[k]["p_holm"] = p
        res[k]["holm_sig"] = bool(r_)
    res["n_comparisons"] = len(KEYS)
    res["text_controls"] = G["text_controls"]
    res["verdict"] = N938.verdict_93e(res)
    return res


def planted_pool(base):
    def pool(u):
        p = base["body_fl"].get((u[0], len(u)), [])
        if len(p) >= 20:
            return p
        return base["body_l"].get(len(u)) or base["body_l"][min(base["body_l"], key=lambda n: abs(n - len(u)))]
    return pool


def draw_amount(fam, n, rng):
    if fam == "MIX":
        fam = FAMS[int(rng.integers(3))]
    pl = G["pools"][fam]
    lens = G["lens"][fam]
    m = n if n in lens else min(lens, key=lambda x: (abs(x - n), x))
    toks, w = lens[m]
    return tuple(toks[int(rng.choice(len(toks), p=w))]), m == n


def run_plant(args):
    basename, fam, rate, seed = args
    base = G["bases"][basename]
    rng = np.random.default_rng(seed)
    rows = base["rows"]
    n = len(rows)
    sel = sorted(rng.choice(n, size=int(round(rate * n)), replace=False).tolist())
    pw = {p: list(v) for p, v in base["page_words"].items()}
    W = [r["units"] for r in rows]
    exact = 0
    for i in sel:
        r = rows[i]
        L = max(1, len(r["units"]))
        if fam == "NEG":
            cand = [u for par, u in base["body_tok"].get(L, []) if par != r["par"]]
            tok, ex = cand[int(rng.integers(len(cand)))], True
        else:
            tok, ex = draw_amount(fam, L, rng)
        exact += ex
        W[i] = tok
        pg, j = base["first_idx"][r["par"]]
        pw[pg][j] = tok
    s4rows = [W[i] for i in sel]
    res = signatures(W, [r["page"] for r in rows], pw, s4rows, planted_pool(base), rng)
    return dict(base=basename, fam=fam, rate=rate, seed=seed, n_planted=len(sel), exact_length_share=exact / max(1, len(sel)),
                verdict=res["verdict"], amount_like=res["verdict"].startswith("amount-like"),
                stats={k: {x: res[k][x] for x in ("obs", "null_mean", "null_sd", "z", "p", "p_holm", "holm_sig")} for k in KEYS})


def text_controls(rng):
    """round 93's text controls (paragraph first words of laid corpora vs same-page words, 199 draws)."""
    import sim37
    L = C.L
    ctrl = {}
    for name in ["latin", "italian", "subst_latin", "timm", "shuffled_voynich"]:
        if name == "shuffled_voynich":
            ct = L.shuffle_tokens(L.load_corpus("voynich_running", version="10b"), "within_page", 93002)
        elif name == "timm":
            ct = sim37.f3_timm(93001)
        else:
            src = {"latin": "latin_bede", "italian": "italian_dante", "subst_latin": "latin_bede"}[name]
            ft = L.load_full_text(src)
            ct = sim37.lay([list(w) for line in ft for w in line["w"]][:len(sim37.skeleton())])
            if name == "subst_latin":
                ct = L.substitution_encrypt(ct, seed=1)[0]
        pw = collections.defaultdict(list)
        firsts = collections.OrderedDict()
        for t in ct:
            u = tuple(C.split_units(t["u"]))
            pw[t["pg"]].append(u)
            firsts.setdefault(t["par"], (t["pg"], u))
        o2 = N938.word_stats([w for _, w in firsts.values()])
        nh, nt = [], []
        for _ in range(SP):
            sim = [pw[pg][rng.integers(len(pw[pg]))] for pg, _ in firsts.values()]
            s = N938.word_stats(sim)
            nh.append(s["hapax"])
            nt.append(s["top5"])
        ctrl[name] = dict(B_S5a=T.summarize(o2["hapax"], nh, True), B_S5b=T.summarize(o2["top5"], nt, True))
    return ctrl


def gate_summary(runs):
    out = {}
    by = collections.defaultdict(list)
    for r in runs:
        by[(r["base"], r["fam"], r["rate"])].append(r)
    for (b, f, rate), rs in sorted(by.items()):
        k = f"{b}|{f}|{rate}"
        out[k] = {"n": len(rs), "amount_like_share": sum(r["amount_like"] for r in rs) / len(rs),
                  "exact_length_share": float(np.mean([r["exact_length_share"] for r in rs])),
                  "median_z": {s: float(np.median([r["stats"][s]["z"] for r in rs if r["stats"][s]["z"] is not None])) for s in KEYS},
                  "holm_sig_share": {s: sum(r["stats"][s]["holm_sig"] for r in rs) / len(rs) for s in KEYS}}
    return out


def main():
    t0 = time.time()
    pools = json.load(open(RES / "t2_pools.json"))["pools"]
    G["pools"] = pools
    G["lens"] = {}
    for f, d in pools.items():
        byl = collections.defaultdict(list)
        for tok, c in d.items():
            byl[len(tok)].append((tok, c))
        G["lens"][f] = {n: ([t for t, _ in v], np.array([c for _, c in v], float) / sum(c for _, c in v)) for n, v in byl.items()}
    G["bases"] = {"voynich": base_voynich(), "bede": base_bede()}
    G["text_controls"] = text_controls(np.random.default_rng(110099))
    print("text controls", {k: (round(v["B_S5a"]["z"], 2), round(v["B_S5a"]["p"], 3)) for k, v in G["text_controls"].items()},
          "%.0fs" % (time.time() - t0), flush=True)
    jobs = []
    for fi, fam in enumerate(FAMS):
        for ri, rate in enumerate(RATES):
            for j in range(NSEED):
                jobs.append(("voynich", fam, rate, 110300 + 100 * fi + j + 10000 * ri))
        for j in range(NSEED):
            jobs.append(("bede", fam, 1.0, 130300 + 100 * fi + j))
    for j in range(NSEED):
        jobs.append(("voynich", "NEG", 1.0, 110700 + j))
    done = {}
    if CK.exists():
        for line in open(CK):
            r = json.loads(line)
            done[(r["base"], r["fam"], r["rate"], r["seed"])] = r
    todo = [j for j in jobs if tuple(j) not in done]
    print("t2 runs", len(jobs), "to do", len(todo), flush=True)
    with mp.get_context("fork").Pool(2) as pool, open(CK, "a") as fh:
        for i, r in enumerate(pool.imap_unordered(run_plant, todo, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            done[(r["base"], r["fam"], r["rate"], r["seed"])] = r
            if (i + 1) % 10 == 0:
                print("t2 runs", i + 1, "/", len(todo), "%.0fs" % (time.time() - t0), flush=True)
    runs = [done[tuple(j)] for j in jobs]
    gs = gate_summary(runs)
    g_pos = {f: gs[f"voynich|{f}|1.0"]["amount_like_share"] >= 0.8 for f in FAMS}
    g_neg = gs["voynich|NEG|1.0"]["amount_like_share"] <= 0.2
    sv = G["text_controls"]["shuffled_voynich"]
    shuf_quiet = sv["B_S5a"]["p"] >= 0.05 and sv["B_S5b"]["p"] >= 0.05
    controls = {"gate_summary": gs, "G2_pos": g_pos, "G2_neg": g_neg, "shuffled_quiet": shuf_quiet,
                "text_controls": G["text_controls"], "runs": runs}
    json.dump(controls, open(RES / "t2_controls.json", "w"), indent=1, default=float)
    print("G2_pos", g_pos, "G2_neg", g_neg, gs["voynich|NEG|1.0"]["amount_like_share"], "shuffled quiet", shuf_quiet, flush=True)
    for k, v in gs.items():
        print(k, "amount-like", round(v["amount_like_share"], 2), "exact len", round(v["exact_length_share"], 2),
              "median z", {s: round(x, 2) for s, x in v["median_z"].items()}, flush=True)
    # ---------------- Voynich (after the controls are on disk)
    base = G["bases"]["voynich"]
    rows = base["rows"]
    gw = [r for r in rows if r["opener_i"] == 0]

    def gpool(u):   # round 93: body words with the same initial gallows and length (fallbacks as round 93)
        return base["body_by_g"].get((u[0], len(u))) or base["body_by_g"].get((u[0], 3)) or [("#",)]

    def gpool3(u):
        return base["body_by_g"].get((u[0], len(u))) or [tuple(u)]
    rng = np.random.default_rng(110100)
    W = [r["units"] for r in rows]
    # B-S4 and B-S3 use different fallbacks in round 93; both are reproduced
    res = signatures(W, [r["page"] for r in rows], base["page_words"], [r["units"] for r in gw], gpool, rng)
    s3 = signatures(W, [r["page"] for r in rows], base["page_words"], [r["units"] for r in gw], gpool3, np.random.default_rng(110101))
    res["B_S3"] = s3["B_S3"]
    rej, adj = C.holm([res[k]["p"] for k in KEYS])
    for k, p, r_ in zip(KEYS, adj, rej):
        res[k]["p_holm"] = p
        res[k]["holm_sig"] = bool(r_)
    res["verdict"] = N938.verdict_93e(res)
    r93 = json.load(open(BASE / "results93" / "number_word.json"))
    ok_instr = g_pos["MIX"] and g_neg
    verdict = (res["verdict"] if ok_instr else "inconclusive (instrument)")
    out = {"voynich": res, "gates": {"G2_pos": g_pos, "G2_neg": g_neg, "shuffled_quiet": shuf_quiet},
           "families_detectable": [f for f in FAMS[:3] if g_pos[f]], "families_not_detectable": [f for f in FAMS[:3] if not g_pos[f]],
           "verdict_T2": verdict,
           "round93_28_family": {k: {x: r93[k].get(x) for x in ("obs", "z", "p", "p_holm", "holm_sig")} for k in KEYS},
           "round93_verdict": r93.get("verdict"), "seconds": time.time() - t0}
    json.dump(out, open(RES / "t2_voynich.json", "w"), indent=1, default=float)
    print("VOYNICH", {k: (round(res[k]["obs"], 3), round(res[k]["z"], 2) if res[k]["z"] is not None else None, res[k]["p_holm"]) for k in KEYS})
    print("T2 verdict:", verdict, "| detectable:", out["families_detectable"], "%.0fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
