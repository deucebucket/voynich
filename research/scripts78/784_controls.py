#!/usr/bin/env python3
"""Round 78 controls (prereg 'Controls'): planted register, opener plant, shuffled labels, paragraph split,
random rotation, language/generator texts on the Voynich unit skeleton.

    python3 scripts78/784_controls.py [--seeds 30] [--perm 1000]   -> results78/controls.json"""
import argparse, copy, importlib.util, json, sys, time
import numpy as np
import lib78 as G

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=30)
ap.add_argument("--perm", type=int, default=1000)
ap.add_argument("--only", default="")
args = ap.parse_args()

spec = importlib.util.spec_from_file_location("t783", G.BASE / "scripts78/783_tests.py")
T = importlib.util.module_from_spec(spec); sys.argv_save = sys.argv; spec.loader.exec_module(T)
spec2 = importlib.util.spec_from_file_location("nulls23", G.BASE / "scripts23/sf23/nulls.py")
N23 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(N23)

UNITS = G.load_units()
LAY = np.array([u["lay"] for u in UNITS])
PAGE = np.array([u["pg"] for u in UNITS])
BLOCKS = dict(page=PAGE)
PLAN = [p for p in T.PRIMARY_A]  # 10 A tests (page blocks)


def with_words(units, words_per_unit):
    out = []
    for u, ws in zip(units, words_per_unit):
        v = dict(u); v["words"] = ws; out.append(v)
    return out


def shuffle_within_page(units, rng):
    by = {}
    for i, u in enumerate(units):
        by.setdefault(u["pg"], []).append(i)
    new = [None] * len(units)
    for pg, idx in by.items():
        pool = [w for i in idx for w in units[i]["words"]]
        rng.shuffle(pool)
        j = 0
        for i in idx:
            n = len(units[i]["words"]); new[i] = pool[j:j + n]; j += n
    return with_words(units, new)


def fill_text(units, words, rng):
    start = int(rng.integers(len(words)))
    new, j = [], start
    for u in units:
        n = len(u["words"]); ws = []
        for _ in range(n):
            ws.append(words[j % len(words)]); j += 1
        new.append(ws)
    return with_words(units, new)


def plant(units, feat, rng, X=("RING", "LABEL"), p=None):
    new = []
    for u in units:
        ws = [list(w) for w in u["words"]]
        if u["lay"] in X:
            for i, w in enumerate(ws):
                if feat == "F_o" and not G.f_o(w) and rng.random() < (p or 0.20):
                    ws[i] = ["o"] + w
                elif feat == "F_otok" and rng.random() < (p or 0.10):
                    ws[i] = ["o", "t" if rng.random() < 0.5 else "k"] + w
                elif feat == "F_qo" and G.f_qo(w) and rng.random() < (p or 0.5):
                    ws[i] = w[1:] if len(w) > 1 else ["o"]
                elif feat == "F_end" and w and w[-1] == "y" and rng.random() < (p or 0.3):
                    ws[i] = w[:-1] + ["l"]
        new.append(ws)
    return with_words(units, new)


def run_A(units, lay=LAY, plan=PLAN, seed=0):
    res = T.run_A(units, lay, BLOCKS, plan, n_perm=args.perm, seed0=seed, stats_cache={})
    return [dict(X=r.get("X"), feat=r.get("feat"), pos=r.get("pos"), D=r.get("D"), p=r.get("p", 1.0) if r.get("D") is not None else 1.0)
            for r in res]


def summarise(runs):
    """runs: list over seeds of lists of test dicts -> per test share significant and median D."""
    out = []
    for j in range(len(runs[0])):
        ps = np.array([r[j]["p"] for r in runs]); Ds = np.array([r[j]["D"] if r[j]["D"] is not None else np.nan for r in runs])
        out.append(dict(X=runs[0][j]["X"], feat=runs[0][j]["feat"], pos=runs[0][j]["pos"],
                        share_sig=float(np.mean(ps < 0.05)), median_D=float(np.nanmedian(Ds)), n=len(ps)))
    return out


def language_words(name, enc=False):
    toks = G.L.load_corpus(name)
    if enc:
        toks, _ = G.L.substitution_encrypt(toks, seed=1)
        return [list(t["u"]) for t in toks]
    return [G.letters_units(t["w"]) for t in toks]


def main():
    res = {}
    S = args.seeds
    t0 = time.time()
    only = set(args.only.split(",")) if args.only else None
    def want(k): return only is None or k in only

    # ---- positive: planted register on shuffled Voynich (each feature; scored on its own tests)
    if want("plant"):
        for feat in G.FEATS:
            runs = []
            for s in range(S):
                rng = np.random.default_rng(78100 + s)
                u = plant(shuffle_within_page(UNITS, rng), feat, rng)
                plan = [p for p in PLAN if p[1] == feat]
                runs.append(run_A(u, plan=plan, seed=78100 + s))
            res[f"plant_{feat}"] = summarise(runs)
            print("plant", feat, res[f"plant_{feat}"], round(time.time() - t0), flush=True)
        # weaker plant for F_o (+0.10) to show the detection floor
        runs = []
        for s in range(S):
            rng = np.random.default_rng(78150 + s)
            u = plant(shuffle_within_page(UNITS, rng), "F_o", rng, p=0.10)
            runs.append(run_A(u, plan=[p for p in PLAN if p[1] == "F_o"], seed=78150 + s))
        res["plant_F_o_p0.10"] = summarise(runs)
        print("plant F_o 0.10", res["plant_F_o_p0.10"], flush=True)
    # ---- positive #292: Bede / Dante with 0.2 o-prefix on ring/label units
    if want("lang_plant"):
        for name, seed0 in (("latin_bede", 78130), ("italian_dante", 78160)):
            W = language_words(name); runs = []
            for s in range(S):
                rng = np.random.default_rng(seed0 + s)
                u = plant(fill_text(UNITS, W, rng), "F_o", rng)
                runs.append(run_A(u, plan=[p for p in PLAN if p[1] == "F_o"], seed=seed0 + s))
            res[f"plant_F_o_{name}"] = summarise(runs)
            print("plant lang", name, res[f"plant_F_o_{name}"], flush=True)
    # ---- negative: layout labels permuted over whole loci within page
    if want("relabel"):
        runs = []
        for s in range(S):
            rng = np.random.default_rng(78300 + s)
            lay = LAY.copy()
            for pg in np.unique(PAGE):
                idx = np.where(PAGE == pg)[0]; lay[idx] = rng.permutation(lay[idx])
            runs.append(run_A(UNITS, lay=lay, seed=78300 + s))
        res["neg_relabel"] = summarise(runs); print("relabel", res["neg_relabel"], flush=True)
    # ---- negative: paragraph-vs-paragraph split within page
    if want("parasplit"):
        runs = []
        plan = [("PSEU", f, "TOK", "page") for f in G.FEATS] + [("PSEU", "F_o", "START", "page")]
        for s in range(S):
            rng = np.random.default_rng(78400 + s)
            lay = LAY.copy()
            for pg in np.unique(PAGE):
                idx = np.where((PAGE == pg) & (LAY == "PARA"))[0]
                if len(idx) >= 2:
                    pick = rng.choice(idx, size=len(idx) // 2, replace=False); lay[pick] = "PSEU"
            runs.append(run_A(UNITS, lay=lay, plan=plan, seed=78400 + s))
        res["neg_parasplit"] = summarise(runs); print("parasplit", res["neg_parasplit"], flush=True)
    # ---- negatives: language / generator texts on the skeleton, and shuffled Voynich
    if want("texts"):
        texts = {"latin_bede": language_words("latin_bede"), "italian_dante": language_words("italian_dante"),
                 "enc_bede": language_words("latin_bede", enc=True)}
        for k, (name, W) in enumerate(texts.items()):
            runs = []
            for s in range(S):
                rng = np.random.default_rng(78600 + 30 * k + s)
                runs.append(run_A(fill_text(UNITS, W, rng), seed=78600 + 30 * k + s))
            res[f"neg_{name}"] = summarise(runs); print(name, res[f"neg_{name}"], flush=True)
        runs = []
        flat = [dict(u=w, w="".join(w)) for u in UNITS for w in u["words"]]
        for s in range(S):
            gen = N23.timm_tokens(flat, 78690 + s)
            new, j = [], 0
            for u in UNITS:
                n = len(u["words"]); new.append([g["u"] for g in gen[j:j + n]]); j += n
            runs.append(run_A(with_words(UNITS, new), seed=78690 + s))
        res["neg_timm"] = summarise(runs); print("timm", res["neg_timm"], flush=True)
        runs = []
        for s in range(S):
            rng = np.random.default_rng(78720 + s)
            runs.append(run_A(shuffle_within_page(UNITS, rng), seed=78720 + s))
        res["neg_shuffled_voynich"] = summarise(runs); print("shuffled", res["neg_shuffled_voynich"], flush=True)
    # ---- opener controls (test B)
    if want("opener"):
        rs = json.load(open(G.RES / "ring_starts.json"))
        el, locked, zod = T.ring_sets(UNITS, rs)
        ks = [rs["rings"][u["ln"]]["k"] for u in locked]
        pos_sig, neg_zl, neg_gap = [], [], []
        for s in range(S):
            rng = np.random.default_rng(78200 + s)
            rw = []
            for u, k in zip(locked, ks):
                ws = [list(w) for w in u["words"]]; rng.shuffle(ws)
                if rng.random() < 0.5:
                    cand = [w for w in ws if G.f_otok(w)] or [w for v in UNITS if v["pg"] == u["pg"] for w in v["words"] if G.f_otok(w)]
                    if cand:
                        ws[k] = list(cand[int(rng.integers(len(cand)))])
                rw.append(ws)
            r = T.opener(rw, ks, n_draw=5000, seed=78200 + s, pages=[u["pg"] for u in locked])
            pos_sig.append(r["p"] < 0.05)
            rng2 = np.random.default_rng(78500 + s)
            rz = T.opener([u["words"] for u in el], [int(rng2.integers(len(u["words"]))) for u in el], n_draw=5000,
                          seed=78500 + s, pages=[u["pg"] for u in el])
            rg = T.opener([u["words"] for u in locked], [int(rng2.integers(len(u["words"]))) for u in locked], n_draw=5000,
                          seed=78550 + s, pages=[u["pg"] for u in locked])
            neg_zl.append(rz["p"] < 0.05); neg_gap.append(rg["p"] < 0.05)
        res["opener_plant"] = dict(share_sig=float(np.mean(pos_sig)), n=S, n_locked=len(locked))
        res["opener_random_rotation_zl"] = dict(share_sig=float(np.mean(neg_zl)), n=S)
        res["opener_random_rotation_gap"] = dict(share_sig=float(np.mean(neg_gap)), n=S)
        print("opener", res["opener_plant"], res["opener_random_rotation_zl"], res["opener_random_rotation_gap"], flush=True)
    path = G.RES / ("controls.json" if not only else f"controls_{'_'.join(sorted(only))}.json")
    json.dump(dict(seeds=S, perm=args.perm, results=res), open(path, "w"), indent=1, default=float)
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
