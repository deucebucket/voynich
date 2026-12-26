# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 160a step 3: the preregistered family T1-T4 on the real pool-level data, own-shuffle summary, secondaries, verdicts.
  python3 scripts160a/1603_eval.py
Refuses to run unless V1, V2, V3 (results160a/segmentation_160a.json, eyecheck_160a.json), the render-fidelity gate and both
negative controls (results160a/controls_160a.json) pass.  A test whose own positive control failed is reported but UNTESTABLE.
Writes results160a/eval_160a.json."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib160a import *  # noqa

B, SEED = 20000, 160010
SHUF_SEEDS = range(160100, 160130)
FLOOR = 0.20
OWNER = {"T1": "greener downstream", "T2": "darker downstream", "T3": "greener lower", "T4": "darker lower"}
OPP = {"T1": "bluer downstream", "T2": "lighter downstream", "T3": "bluer lower", "T4": "lighter lower"}


def gates():
    seg = json.load(open(R160 / "segmentation_160a.json"))
    eyef = R160 / "eyecheck_160a.json"
    if not eyef.exists():
        sys.exit("REFUSED: results160a/eyecheck_160a.json (V3 eye check) is missing")
    eye = json.load(open(eyef))
    ctrlf = R160 / "controls_160a.json"
    if not ctrlf.exists():
        sys.exit("REFUSED: results160a/controls_160a.json missing (run 1602_controls.py first)")
    ctrl = json.load(open(ctrlf))
    g = dict(V1=seg["V1"]["pass"], V2=seg["V2"]["pass"], V3=eye["passed"], render=ctrl["gates"]["render"],
             negative=ctrl["gates"]["negative"])
    bad = [k for k, v in g.items() if not v]
    if bad:
        sys.exit(f"REFUSED: gate(s) failed: {bad}")
    return seg, eye, ctrl, g


def shuffle_summary(D, t, obs):
    m, pr, _ = TESTS[t]
    vals = []
    for s in SHUF_SEEDS:
        rng = np.random.default_rng(s)
        sv = {}
        for p in PAGES:
            ys = [u.get(m) for u in D[p]]
            sv[p] = [ys[i] for i in rng.permutation(len(ys))]
        G = build_groups(D, m, pr, vals=sv)
        vals.append(M664.stat_sp(G)[0])
    a = np.array(vals, float)
    return dict(n=len(a), mean=float(a.mean()), sd=float(a.std(ddof=1)), z=float((obs - a.mean()) / a.std(ddof=1)),
                ratio=float(obs / a.mean()) if a.mean() != 0 else None)


def partial(D, m, rng):
    """hops | height, Freedman-Lane (R66 stat_partial), pages with >= 3 units; two-sided p."""
    G = []
    for p in PAGES:
        us = [u for u in D[p] if u.get(m) is not None and u.get("hops") is not None]
        if len(us) < 3:
            continue
        x = rankdata([u["hops"] for u in us]); h = rankdata([u["height"] for u in us]); y = rankdata([u[m] for u in us])
        Z = np.c_[np.ones(len(h)), h]; proj = Z @ np.linalg.pinv(Z)
        ex = x - proj @ x
        if np.allclose(ex, 0) or len(set(y)) < 2:
            continue
        ey = y - proj @ y
        if np.std(ex) < 1e-9 or np.std(ey) < 1e-9:      # zero-variance residual -> undefined correlation; page skipped
            continue
        G.append((p, ex, ey, proj))
    obs, null = M664.stat_partial(G, rng, B)
    if not G:
        return dict(stat=None, pages=0)
    return dict(stat=float(obs), p=float((1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (1 + B)), pages=len(G),
                units=int(sum(len(e) for _, e, _, _ in G)))


def chains(D, seg, rng):
    byid = {(p, u["id"]): u for p in PAGES for u in D[p]}
    diffs = {"hue": [], "darkness": []}; used = []
    for row in seg["pages"]:
        for a, b in row["chain_pairs"]:
            ua, ub = byid.get((row["page"], a)), byid.get((row["page"], b))
            if ua is None or ub is None:
                continue
            used.append([row["page"], a, b])
            for m in diffs:
                diffs[m].append(ub[m] - ua[m])
    out = dict(n_pairs=len(used), pairs=used)
    for m, d in diffs.items():
        d = np.array(d, float)
        if len(d) == 0:
            out[m] = None
            continue
        signs = rng.choice([-1.0, 1.0], size=(B, len(d)))
        null = (signs * d).mean(1)
        obs = d.mean()
        out[m] = dict(mean_down_minus_up=float(obs), p_signflip=float((1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (1 + B)),
                      n_neg=int((d < 0).sum()), n_pos=int((d > 0).sum()))
    return out


def main():
    seg, eye, ctrl, g = gates()
    D = load_all(eye["scores"])
    rng = np.random.default_rng(SEED)
    fam = family(D, rng, B)
    tests = {}
    for t, (m, pr, s) in TESTS.items():
        r = fam[t]
        r["own_shuffle"] = shuffle_summary(D, t, r["stat"])
        pos = ctrl["gates"]["positive"][t]
        sig = bool(r["p_holm"] < 0.05 and abs(r["stat"]) >= FLOOR)
        if not pos:
            v = "UNTESTABLE"
        else:
            v = "SIGNAL" if sig else "NULL"
        r.update(outcome=m, predictor=pr, owner_sign=s, positive_control_pass=pos, verdict=v,
                 direction=None if v != "SIGNAL" else (OWNER[t] if np.sign(r["stat"]) == s else OPP[t]),
                 would_meet_signal_rule_if_testable=sig)
        tests[t] = r
        print(t, m, pr, {k: r[k] for k in ("stat", "p", "p_holm", "pages", "units", "verdict")}, flush=True)
    interp = [t for t in tests if tests[t]["verdict"] != "UNTESTABLE"]
    sigs = [t for t in interp if tests[t]["verdict"] == "SIGNAL"]
    if not interp:
        rv = "UNTESTABLE_INSTRUMENT"
    elif sigs:
        dirs = {np.sign(tests[t]["stat"]) == tests[t]["owner_sign"] for t in sigs}
        rv = "CERTIFIED_SIGNAL" + (" (mixed)" if len(dirs) > 1 else "")
    else:
        rv = "CERTIFIED_NULL"
    hue_sig = [t for t in ("T1", "T3") if tests[t]["verdict"] == "SIGNAL"]
    if any(np.sign(tests[t]["stat"]) < 0 for t in hue_sig):
        owner = "supported"
    elif sigs and not any(np.sign(tests[t]["stat"]) == tests[t]["owner_sign"] for t in sigs):
        owner = "contradicted"
    elif tests["T1"]["verdict"] == "UNTESTABLE" and tests["T3"]["verdict"] == "UNTESTABLE":
        owner = "not testable (both hue tests failed their positive control; darkness alone is never read as worse water)"
    else:
        owner = "not shown"

    # secondaries (not in the family)
    sec = {}
    for m in ("chroma", "blue_share"):
        for pr in ("hops", "height"):
            sec[f"{m}~{pr}"] = pooled_test(build_groups(D, m, pr), rng, B)
    for m in ("hue", "darkness"):
        sec[f"partial_{m}~hops|height"] = partial(D, m, rng)
    Dp = {p: [u for u in D[p] if u["type"] == "pool"] for p in PAGES}
    sec["pools_only"] = family(Dp, rng, B)
    sec["chain_pairs"] = chains(D, seg, rng)

    units = [dict(page=p, id=u["id"], type=u["type"], hops=u["hops"], height=u["height"], n_water=u["n_water"],
                  hue=u["hue"], darkness=u["darkness"], chroma=u["chroma"], blue_share=u["blue_share"]) for p in PAGES for u in D[p]]
    out = dict(prereg="scripts160a/PREREG160A_R24B_POOL_LEVEL_REPAIR.md + PREREG160A_ADDENDUM_A.md", gates=g,
               positive_gate=ctrl["positive_gate"], B=B, seed=SEED, tests=tests, round_verdict=rv, owner_reading=owner,
               secondary=sec, n_units=len(units), units=units)
    json.dump(out, open(R160 / "eval_160a.json", "w"), indent=1, default=float)
    print("ROUND", rv, "| Owner:", owner)
    print(json.dumps({k: (v.get("stat"), v.get("p")) if isinstance(v, dict) and "stat" in v else None for k, v in sec.items()}, default=float))
    print("pools_only", {t: (v["stat"], v["p_holm"]) for t, v in sec["pools_only"].items()})
    print("chains", {m: sec["chain_pairs"][m] for m in ("hue", "darkness")}, sec["chain_pairs"]["n_pairs"])


if __name__ == "__main__":
    main()
