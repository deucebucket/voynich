#!/usr/bin/env python3
"""Round 62: positive control (Culpeper, London Dispensatory 1653) and the simulated recipe
pipeline check. Prereg PREREG62_DENOMINATIONS.md. Writes results62/controls_positive.json."""
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common62 as C  # noqa: E402


def run(name, toks, tier_fn, recipe_fn, classes, pool_pred, do_p4=True):
    t0 = time.time()
    r = {"n_tokens": len(toks)}
    r["P1a"] = C.p1a(toks, tier_fn, recipe_fn)
    r["P1b"] = C.p1b(toks, lambda t: tier_fn(t) > 0, recipe_fn)
    r["P2"] = C.p2(toks, tier_fn, scope=recipe_fn)
    r["P2_whole"] = C.p2(toks, tier_fn, n_perm=2000)
    r["P2_adjacent"] = C.p2_adjacent(toks, tier_fn, scope=recipe_fn)
    r["P3"] = C.p3(toks, classes, pool_pred, key=name)
    if do_p4:
        r["P4"] = C.p4_voynich(toks, tier_fn)
    r["pass"] = {"P1b": r["P1b"]["p_one_sided"] < C.ALPHA, "P2": r["P2"]["p_one_sided"] < C.ALPHA,
                 "P3": r["P3"]["_pass"]}
    print(name, round(time.time() - t0), "s", r["pass"], flush=True)
    return r


if __name__ == "__main__":
    L_line = C.recipe_line_len()
    cul = C.culpeper(L_line)
    out = {"line_len": L_line}
    signs = {C.SIGN_NAME[s]: (lambda s: lambda t: t["w"] == s)(s) for s in ("ʒ", "℥", "℔")}
    out["culpeper"] = run("culpeper", cul, C.tier_sign, lambda t: t["se"] == "compounds", signs,
                          lambda t: C.tier_sign(t) == 0)
    sim = C.simulate_recipe()
    simcls = {f"U{k}": (lambda k: lambda t: t["w"] == f"U{k}")(k) for k in (1, 2, 3)}
    out["simulation"] = run("simulation", sim, C.tier_sim, lambda t: t["se"] in C.RECIPE_SECTIONS,
                            simcls, lambda t: C.tier_sim(t) == 0, do_p4=False)
    C.dump("controls_positive.json", out)
