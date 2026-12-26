#!/usr/bin/env python3
"""Round 25 analysis: negative control, random-deletion nulls, Voynich / shuffled / fake verdicts,
exploratory dy/da merge and p->t, f->k.  Pass rule exactly as the prereg, with (a) read as
z >= 3 AND Holm-adjusted one-sided normal p < 0.05 over all glyph x mode tests of that text.
Writes results25/negative_control.json, results25/verdict.json, results25/exploratory.json."""
import collections
import json
import math

import numpy as np

import m25 as M

ALPHA = 0.05


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def p_one_sided(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def range_dist(x, lo, hi):
    return max(0.0, lo - x, x - hi)


def main():
    fb, s, w, tau, _ = M.pool()
    clean = {r["spec"]["base"]: r for r in M.load_stage("clean").values()}
    cvec = {b: M.vec_of(r["features"]) for b, r in clean.items()}
    excl = lambda b: (M.OWN_CORPUS[b],) if b in M.OWN_CORPUS else ()
    dn = lambda v, b: M.d_near(v, excl(b))

    # ---------------- negative control: real letters of the control languages
    negd = collections.defaultdict(dict)
    for r in M.load_stage("neg").values():
        sp = r["spec"]
        b = sp["base"]
        negd[(b, sp["mode"])][sp["target"]] = dn(cvec[b], b)[0] - dn(M.vec_of(r["features"]), b)[0]
    p95 = {b: {m: float(np.percentile(list(negd[(b, m)].values()), 95)) for m in M.MODES} for b in M.CONTROL_LANGS}
    neg_out = {"improvement_definition": "D_near(clean) - D_near(muted); pool = round-15b base languages minus the text's own corpus",
               "d_near_clean": {b: dn(cvec[b], b) for b in M.CONTROL_LANGS},
               "p95": p95, "max": {b: {m: max(negd[(b, m)].items(), key=lambda x: x[1]) for m in M.MODES} for b in M.CONTROL_LANGS},
               "share_improving": {b: {m: float(np.mean([v > 0 for v in negd[(b, m)].values()])) for m in M.MODES} for b in M.CONTROL_LANGS},
               "per_letter": {f"{b}|{m}": negd[(b, m)] for b in M.CONTROL_LANGS for m in M.MODES}}
    json.dump(neg_out, open(M.R25 / "negative_control.json", "w"), indent=1)
    print("p95", json.dumps(p95), "\nshare improving", json.dumps(neg_out["share_improving"]))
    print("max", json.dumps(neg_out["max"]))
    if not json.load(open(M.R25 / "pc_verdict.json"))["method_pass"]:
        print("positive control failed: negative control written, Voynich verdict not computed")
        return

    ctrl_core = {b: clean[b]["core"] for b in M.CONTROL_LANGS}
    rng = {k: (min(c[k] for c in ctrl_core.values()), max(c[k] for c in ctrl_core.values())) for k in M.CORE}

    def verdict(text, mute_stage, null_stage):
        base_r = clean[text]
        V = cvec[text]
        dV, nV = dn(V, text)
        nulls = collections.defaultdict(list)
        for r in M.load_stage(null_stage).values():
            sp = r["spec"]
            if sp["base"] == text:
                nulls[(sp["for"], sp["mode"])].append(r)
        rows = {}
        for r in M.load_stage(mute_stage).values():
            sp = r["spec"]
            if sp["base"] != text or sp["op"] != "mute":
                continue
            key = (sp["target"], sp["mode"])
            nr = nulls.get(key, [])
            if len(nr) < 2:
                continue
            d1, n1 = dn(M.vec_of(r["features"]), text)
            dnull = np.array([dn(M.vec_of(x["features"]), text)[0] for x in nr])
            mu, sd = float(dnull.mean()), float(dnull.std(ddof=1))
            z = (mu - d1) / sd if sd > 1e-12 else 0.0
            imp = dV - d1
            core_m = r["core"]
            moves = {}
            toward = away_viol = 0
            for k in M.CORE:
                lo, hi = rng[k]
                d0, dm = range_dist(base_r["core"][k], lo, hi), range_dist(core_m[k], lo, hi)
                nsd = float(np.std([x["core"][k] for x in nr], ddof=1))
                t = dm < d0 - 1e-12
                a = (dm - d0) > nsd
                toward += t
                away_viol += a
                moves[k] = {"voynich": base_r["core"][k], "muted": core_m[k], "dist_before": d0, "dist_after": dm,
                            "null_sd": nsd, "toward": bool(t), "away_beyond_null": bool(a)}
            rows[f"{key[0]}|{key[1]}"] = {
                "target": key[0], "mode": key[1], "n_affected": M.mute(text, key[0], key[1])[1] if False else None,
                "d_near": d1, "nearest": n1, "d_over_tau": d1 / tau, "improvement": imp,
                "null_mean": mu, "null_sd": sd, "null_n": len(nr), "z": z, "p": p_one_sided(z),
                "beats_p95": {b: bool(imp > p95[b][key[1]]) for b in M.CONTROL_LANGS},
                "core_toward": toward, "core_away_beyond_null": away_viol, "core": moves,
                "n_tokens": r["n_tokens"], "n_units": r["n_units"]}
        keys = list(rows)
        adj = holm([rows[k]["p"] for k in keys])
        for k, a in zip(keys, adj):
            x = rows[k]
            x["p_holm"] = a
            x["a"] = bool(x["z"] >= 3 and a < ALPHA and x["improvement"] > 0)
            x["b"] = all(x["beats_p95"].values())
            x["c"] = bool(x["core_toward"] >= 2 and x["core_away_beyond_null"] == 0)
            x["candidate"] = x["a"] and x["b"] and x["c"]
        return {"d_near_clean": dV, "nearest_clean": nV, "d_over_tau_clean": dV / tau, "n_tests": len(rows),
                "candidates": [k for k in keys if rows[k]["candidate"]],
                "n_pass_a": sum(rows[k]["a"] for k in keys), "n_pass_b": sum(rows[k]["b"] for k in keys),
                "n_pass_c": sum(rows[k]["c"] for k in keys), "rows": rows}

    out = {"tau": tau, "control_core_range": rng, "alpha_holm": ALPHA,
           "voynich": verdict("voynich", "voy", "null"),
           "shuffled": verdict("shuffled", "ctrl", "ctrl"),
           "fake": verdict("fake", "ctrl", "ctrl"),
           "round23_frames": "not applicable: round 23 passed no method variant"}
    for t in ("voynich", "shuffled", "fake"):
        for k, x in out[t]["rows"].items():
            x["n_affected"] = M.mute(t, x["target"], x["mode"])[1]
    json.dump(out, open(M.R25 / "verdict.json", "w"), indent=1)

    # ---------------- exploratory
    ex = M.load_stage("expl")
    V = cvec["voynich"]
    dV = dn(V, "voynich")[0]
    exo = {}
    for op, nop in (("merge", "rndmerge"), ("replace_pf", "rndrep")):
        main_r = [r for r in ex.values() if r["spec"]["op"] == op]
        nr = [r for r in ex.values() if r["spec"]["op"] == nop]
        if not main_r or len(nr) < 2:
            continue
        r = main_r[0]
        d1, n1 = dn(M.vec_of(r["features"]), "voynich")
        dnull = np.array([dn(M.vec_of(x["features"]), "voynich")[0] for x in nr])
        mu, sd = float(dnull.mean()), float(dnull.std(ddof=1))
        core = {}
        for k in M.CORE:
            lo, hi = rng[k]
            d0, dm = range_dist(clean["voynich"]["core"][k], lo, hi), range_dist(r["core"][k], lo, hi)
            core[k] = {"voynich": clean["voynich"]["core"][k], "transformed": r["core"][k],
                       "null_mean": float(np.mean([x["core"][k] for x in nr])), "null_sd": float(np.std([x["core"][k] for x in nr], ddof=1)),
                       "toward_control_range": bool(dm < d0 - 1e-12)}
        exo[op] = {"d_near": d1, "nearest": n1, "d_over_tau": d1 / tau, "improvement": dV - d1,
                   "null_op": nop, "null_n": len(nr), "null_mean": mu, "null_sd": sd,
                   "z": (mu - d1) / sd if sd > 1e-12 else 0.0,
                   "real_letter_p95_M1": {b: p95[b]["M1"] for b in M.CONTROL_LANGS},
                   "features": r["features"], "core": core, "n_units": r["n_units"]}
    inv = json.load(open(M.R25 / "inventory.json"))
    exo["counts"] = inv["exploratory"]
    json.dump(exo, open(M.R25 / "exploratory.json", "w"), indent=1)

    for t in ("voynich", "shuffled", "fake"):
        v = out[t]
        print(t, "D_near", round(v["d_near_clean"], 3), v["nearest_clean"], "tests", v["n_tests"], "a", v["n_pass_a"], "b", v["n_pass_b"], "c", v["n_pass_c"], "candidates", v["candidates"])
    print("p95", p95)
    for op, e in exo.items():
        if op != "counts":
            print(op, {k: e[k] for k in ("d_near", "nearest", "improvement", "null_mean", "null_sd", "z")})


if __name__ == "__main__":
    main()
