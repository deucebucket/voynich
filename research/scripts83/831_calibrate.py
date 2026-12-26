#!/usr/bin/env python3
"""Round 83 calibration (prereg scripts83/PREREG83_SQUEEZE_FINAL_SIGN.md).

Voynich halves and the nine metrics, the yardstick s_m from 20 page halvings of each half, the arms
(length-matched units, LA contraction T on FIT), the planted positive control per arm (K 9, p 0.75,
fin_letter, token) with its source spread s_src and its cross-assigned target, the widened yardstick
s_w, the targets (Voynich, N1, N2, PC_IT, PC_LA) with own-half z, controls as candidates, the
pipeline check and the cpl instrument check. Writes results83/calibration.json.
"""
import sys, pathlib, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common83 as K  # noqa: E402

C, L, M9 = K.C, K.L, K.M9
EXTRA = ["close_z", "cpl_z", "lex_ratio", "lex_z"]


def yardstick(half_tokens, seeds=range(8320, 8340)):
    pages = list(dict.fromkeys(t["pg"] for t in half_tokens))
    D = []
    for s in seeds:
        rng = np.random.default_rng(s)
        perm = rng.permutation(len(pages))
        A = {pages[i] for i in perm[:len(pages) // 2]}
        a = K.token_metrics9([t for t in half_tokens if t["pg"] in A])
        b = K.token_metrics9([t for t in half_tokens if t["pg"] not in A])
        D.append([a[m] - b[m] for m in M9])
    D = np.array(D)
    return {m: float(np.std(D[:, i], ddof=1) / 2) for i, m in enumerate(M9)}


def sources(arm, H, words, alpha):
    """Search sources: arm FIT text on Voynich FIT skeleton, held-out text on EVAL skeleton."""
    ai = K.ARMS.index(arm)
    return {h: K.Source(K.lay_words(H[h], words[h]), alpha, tok_seed=8301 + 10 * ai + j)
            for j, h in enumerate(("fit", "eval"))}


def main():
    t0 = time.time()
    out = {"log": []}
    log = lambda s: (print(s, flush=True), out["log"].append(s))
    voy = C.voynich_tokens()
    split = C.split_pages(voy)
    H = C.halves(voy, split)
    SK = {h: C.Skel(H[h]) for h in H}
    V = {h: K.token_metrics9(H[h]) for h in H}
    out["voynich"] = V
    out["n_tokens"] = {h: len(H[h]) for h in H}
    out["n_lines"] = {h: len(K.line_lengths(H[h])) for h in H}
    log(f"Voynich FIT {V['fit']}\nVoynich EVAL {V['eval']}")
    sd_m = {h: yardstick(H[h]) for h in H}
    out["sd_m"] = sd_m
    log(f"s_m EVAL {sd_m['eval']}")

    # --- arms
    arms = {}
    for arm in K.ARMS:
        words, info = K.arm_words(arm, V["fit"]["wl"])
        alpha = K.arm_alpha(words)
        info["alpha"] = alpha
        info["n_alpha"] = len(alpha)
        arms[arm] = (words, alpha)
        out.setdefault("arms", {})[arm] = info
        log(f"arm {arm}: {len(alpha)} units, info { {k: v for k, v in info.items() if k != 'alpha'} }")

    # --- pipeline check: identity partition, p = 0 == plain laid source
    pipe = {}
    for arm in K.ARMS:
        words, alpha = arms[arm]
        src = sources(arm, H, words, alpha)
        h = "eval"
        laid = K.lay_words(H[h], words[h])
        t_plain, _ = C.text_from_units(laid)
        m_plain = K.metrics9(t_plain, SK[h])
        t_id = src[h].squeeze(np.arange(len(alpha)), len(alpha), 0.0)
        m_id = K.metrics9(t_id, SK[h])
        diff = max(abs(m_plain[m] - m_id[m]) for m in M9)
        pipe[arm] = {"max_abs_diff": diff, "pass": diff <= 1e-9, "plain_eval": m_plain}
        log(f"pipeline {arm}: max diff {diff:.2e}")
    out["pipeline_check"] = pipe

    # --- planted positive control per arm; source spread; cross-assigned target
    pcs, s_src, sd_w = {}, {}, {}
    for ai, arm in enumerate(K.ARMS):
        words, alpha = arms[arm]
        rng = np.random.default_rng(K.PC_SEED)
        pkey = K.random_partition(rng, np.arange(len(alpha)), K.PC_K, len(alpha))

        def plant(text_half, skel_half, seed):
            s = K.Source(K.lay_words(H[skel_half], words[text_half]), alpha, tok_seed=seed, type_seed=8391)
            return s.squeeze(pkey, K.PC_K, K.PC_P, "fin_letter", "token")
        same = {h: K.metrics9(plant(h, h, 8390 + j), SK[h]) for j, h in enumerate(("fit", "eval"))}
        s_src[arm] = {m: abs(same["fit"][m] - same["eval"][m]) / 2 for m in M9}
        cross = {"fit": K.metrics9(plant("eval", "fit", 8392), SK["fit"]),
                 "eval": K.metrics9(plant("fit", "eval", 8393), SK["eval"])}
        pcs[arm] = {"same_assigned": same, "metrics": cross, "key": pkey.tolist(),
                    "groups": [[u for u, k in zip(alpha, pkey) if k == g] for g in range(K.PC_K)]}
        sd_w[arm] = {h: {m: float(np.sqrt(sd_m[h][m] ** 2 + s_src[arm][m] ** 2)) for m in M9} for h in H}
        log(f"PC {arm}: s_src {s_src[arm]}\n  target EVAL {cross['eval']}")
    out["s_src"], out["sd_w"], out["pc"] = s_src, sd_w, pcs

    # --- targets
    shuf = {h: L.shuffle_tokens(H[h], "within_page", 8340) for h in H}
    from sf23.nulls import timm_tokens
    tim = timm_tokens(voy, 8)
    timh = {h: [t for t in tim if split[t["pg"]] == h] for h in H}
    assert all(len(timh[h]) == len(H[h]) for h in H)
    tm = {"voynich": V,
          "n1_shuffled": {h: K.token_metrics9(shuf[h]) for h in H},
          "n2_timm": {h: K.token_metrics9(timh[h]) for h in H},
          "pc_IT": pcs["IT"]["metrics"], "pc_LA": pcs["LA"]["metrics"]}
    targets = {}
    for nm, mt in tm.items():
        targets[nm] = {"metrics": mt, "own_z": {}, "own_J9": {}}
        for arm in K.ARMS:
            zo = K.zvec(mt["fit"], mt["eval"], sd_w[arm]["eval"], M9)
            targets[nm]["own_z"][arm] = zo
            targets[nm]["own_J9"][arm] = K.jdist(zo, M9)
        log(f"target {nm}: EVAL {mt['eval']}\n  own z IT {targets[nm]['own_z']['IT']}")
    out["targets"] = targets

    # --- controls as candidates against Voynich EVAL (and cpl instrument check)
    cand = {}
    for nm in ("n1_shuffled", "n2_timm"):
        cand[nm] = {arm: {"z_w": K.zvec(tm[nm]["eval"], V["eval"], sd_w[arm]["eval"], M9),
                          "z_m": K.zvec(tm[nm]["eval"], V["eval"], sd_m["eval"], M9)} for arm in K.ARMS}
    for arm in K.ARMS:
        cand[f"plain_source_{arm}"] = {arm: {"metrics": pipe[arm]["plain_eval"],
                                             "z_w": K.zvec(pipe[arm]["plain_eval"], V["eval"], sd_w[arm]["eval"], M9)}}
    out["candidates"] = cand
    out["instrument_cpl"] = {arm: {"z_w": cand["n1_shuffled"][arm]["z_w"]["cpl"],
                                   "pass": cand["n1_shuffled"][arm]["z_w"]["cpl"] <= -3} for arm in K.ARMS}
    log(f"cpl instrument (N1 z_w <= -3): {out['instrument_cpl']}")
    out["seconds"] = time.time() - t0
    K.jdump(out, K.RES / "calibration.json")
    log(f"done in {out['seconds']:.0f}s")


if __name__ == "__main__":
    main()
