#!/usr/bin/env python3
"""Round 76 calibration (prereg scripts76/PREREG76_T9_SQUEEZE.md).

Voynich halves (stratified alternating pages), the yardstick s_m from 20 page halvings of each
half, the own-half distance (self-ceiling), the controls (plain Bede, plain Dante, encrypted
Bede, within-page shuffled Voynich, Timm fake), the positive-control target (Caesar, known 9-key
squeeze) and instrument checks (vectorised F1 == lm44.KN; fast metrics == lib10).
Writes results76/calibration.json.
"""
import sys, pathlib, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common76 as C  # noqa: E402

L = C.L
M = C.METRICS


def piece_metrics(tokens):
    sk = C.Skel(tokens)
    return C.metrics(C.text_from_tokens(tokens), sk)


def yardstick(half_tokens, seeds=range(7620, 7640)):
    pages = []
    for t in half_tokens:
        if not pages or pages[-1] != t["pg"]:
            pages.append(t["pg"])
    diffs = []
    for s in seeds:
        rng = np.random.default_rng(s)
        perm = rng.permutation(len(pages))
        A = {pages[i] for i in perm[:len(pages) // 2]}
        a = piece_metrics([t for t in half_tokens if t["pg"] in A])
        b = piece_metrics([t for t in half_tokens if t["pg"] not in A])
        diffs.append([a[m] - b[m] for m in M])
    D = np.array(diffs)
    return {m: float(np.std(D[:, i], ddof=1) / 2) for i, m in enumerate(M)}


def lm44_f1(words, f):
    lm = C.lm44()
    tr, _, te = lm.fold_split(words, f)
    kn = lm.KN(tr, 2)
    _, pb = kn.score(te)
    return lm.boundary_stats(pb[2], te)["f1"]


def squeezed_tokens(sk, words, alpha, key, K, variant="plain"):
    src = C.Source(words, sk.n, alpha)
    return C.lay(sk, src.words_units(key, K, variant)), src.squeeze(key, K, variant)


def main():
    t0 = time.time()
    out = {"log": []}
    log = lambda s: (print(s, flush=True), out["log"].append(s))
    voy = C.voynich_tokens()
    split = C.split_pages(voy)
    H = C.halves(voy, split)
    SK = {h: C.Skel(H[h]) for h in H}
    out["split"] = {"n_tokens": {h: len(H[h]) for h in H}, "n_pages": {h: len({t["pg"] for t in H[h]}) for h in H},
                    "pages": split}
    V = {h: piece_metrics(H[h]) for h in H}
    out["voynich"] = V
    out["voynich_extras"] = {h: C.extras(C.text_from_tokens(H[h]), SK[h]) for h in H}
    log(f"Voynich halves {out['split']['n_tokens']}  FIT {V['fit']}  EVAL {V['eval']}")

    # --- instrument checks: vectorised F1 vs lm44.KN; fast metrics vs lib10
    chk = {}
    th = {n: C.text_halves(n) for n in ("latin_bede", "italian_dante", "latin_caesar")}
    tests = {"voynich_full": [t["u"] for t in voy],
             "bede_fit": [list(w) for w in th["latin_bede"]["fit"][:SK["fit"].n]],
             "dante_fit": [list(w) for w in th["italian_dante"]["fit"][:SK["fit"].n]]}
    for nm, words in tests.items():
        t, _ = C.text_from_units(words)
        fast = C.f1_folds(t)
        for f in (0, 5):
            ref = lm44_f1(words, f)
            chk[f"F1_{nm}_fold{f}"] = {"fast": fast[f], "lm44": ref, "absdiff": abs(fast[f] - ref)}
    for h in H:
        toks = H[h]
        t = C.text_from_tokens(toks)
        sk = SK[h]
        hap = np.mean([L.hapax_share(toks[a:b]) for a, b in sk.wins])
        ttr = np.mean([L.type_token_ratio(toks[a:b]) for a, b in sk.wins])
        chk[f"lib10_{h}"] = {"h2": abs(C.h2(t.sym) - L.H2(toks)), "hapax": abs(C.win_ttr_hapax(t.wid, sk)[1] - hap),
                             "ttr": abs(C.win_ttr_hapax(t.wid, sk)[0] - ttr),
                             "dbl": abs(C.dbl(t.wid, sk) - 1000 * L.adjacent_identical_rate(toks, within="line"))}
    out["instrument_checks"] = chk
    f1_ok = all(v["absdiff"] <= 1e-9 for k, v in chk.items() if k.startswith("F1_"))
    lib_ok = all(max(v.values()) <= 1e-9 for k, v in chk.items() if k.startswith("lib10_"))
    out["f1_vectorised_exact"], out["lib10_exact"] = f1_ok, lib_ok
    log(f"F1 vectorised exact: {f1_ok}; lib10 exact: {lib_ok}; {chk}")

    # --- yardstick and own-half
    sd = {h: yardstick(H[h]) for h in H}
    out["sd"] = sd
    zown = C.zvec(V["fit"], V["eval"], sd["eval"])
    out["own_half"] = {"z": zown, "J": C.jdist(zown)}
    log(f"sd {sd}\nown-half z {zown} J {C.jdist(zown):.3f}")

    # --- controls as candidates
    ctl = {}
    def cand(name, toks_by_half, words_by_half=None):
        r = {}
        for h in H:
            toks = toks_by_half[h]
            t = C.text_from_tokens(toks)
            m = C.metrics(t, SK[h])
            r[h] = {"metrics": m, "z": C.zvec(m, V[h], sd[h]), "extras": C.extras(t, SK[h])}
            r[h]["J"] = C.jdist(r[h]["z"])
        r["matched_eval"] = {m: C.matched(r["eval"]["z"], zown, m) for m in M}
        ctl[name] = r
        log(f"{name}: EVAL z {r['eval']['z']} J {r['eval']['J']:.2f}")

    for nm, src in (("bede_plain", "latin_bede"), ("dante_plain", "italian_dante")):
        cand(nm, {"fit": C.lay(SK["fit"], [list(w) for w in th[src]["fit"]]),
                  "eval": C.lay(SK["eval"], [list(w) for w in th[src]["eval"]])})
    lm = C.lm44()
    cand("bede_encrypted", {"fit": C.lay(SK["fit"], lm.encipher([list(w) for w in th["latin_bede"]["fit"][:SK["fit"].n]], 1)),
                            "eval": C.lay(SK["eval"], lm.encipher([list(w) for w in th["latin_bede"]["eval"][:SK["eval"].n]], 1))})
    shuf = {h: L.shuffle_tokens(H[h], "within_page", 7640) for h in H}
    cand("voynich_shuffled", shuf)
    from sf23.nulls import timm_tokens
    tim = timm_tokens(voy, 8)
    timh = {h: [t for t in tim if split[t["pg"]] == h] for h in H}
    cand("timm", timh)
    out["controls"] = ctl
    enc_eq = all(abs(ctl["bede_encrypted"][h]["metrics"][m] - ctl["bede_plain"][h]["metrics"][m]) <= 1e-12
                 for h in H for m in M)
    dbl_ok = ctl["voynich_shuffled"]["eval"]["z"]["dbl"] <= -3
    out["pipeline_check_enc_equals_plain"] = enc_eq
    out["instrument_check_dbl_shuffle"] = {"z": ctl["voynich_shuffled"]["eval"]["z"]["dbl"], "pass": dbl_ok}
    log(f"enc == plain: {enc_eq}; shuffled dbl z {ctl['voynich_shuffled']['eval']['z']['dbl']:.2f} pass {dbl_ok}")

    # --- targets: positive control (Caesar, 9 keys), N1, N2
    ca = th["latin_caesar"]
    calpha = sorted({c for w in ca["fit"] + ca["eval"] for c in w})
    rng = np.random.default_rng(7609)
    pkey = C.random_partition(rng, np.arange(len(calpha)), 9, len(calpha))
    targets = {}
    pc = {}
    for h in H:
        toks, _ = squeezed_tokens(SK[h], ca[h], calpha, pkey, 9)
        pc[h] = toks
    for nm, tb in (("pc_caesar9", pc), ("n1_shuffled", shuf), ("n2_timm", timh)):
        tm = {h: piece_metrics(tb[h]) for h in H}
        zo = C.zvec(tm["fit"], tm["eval"], sd["eval"])
        targets[nm] = {"metrics": tm, "own_z": zo, "own_J": C.jdist(zo)}
        log(f"target {nm}: FIT {tm['fit']} EVAL {tm['eval']} own J {C.jdist(zo):.2f}")
    targets["voynich"] = {"metrics": V, "own_z": zown, "own_J": C.jdist(zown)}
    out["targets"] = targets
    out["pc_partition"] = {"alpha": calpha, "key": pkey.tolist(),
                           "groups": ["".join(c for c, k in zip(calpha, pkey) if k == g) for g in range(9)]}
    out["seconds"] = time.time() - t0
    C.jdump(out, C.RES / "calibration.json")
    log(f"done in {out['seconds']:.0f}s")


if __name__ == "__main__":
    main()
