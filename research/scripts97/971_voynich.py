#!/usr/bin/env python3
"""Round 97 Voynich run (prereg scripts97/PREREG97_CLOSURE_DISTANCE.md): primary curve and targets,
bifolium null, and the secondary analyses 1-8.  Out: results97/voynich.json"""
import os, sys, time, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common97 as C
import lib78

T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def summary(res):
    g = res["full"]["G"]
    return dict(bins=[g[f"bin{b + 1}"].get("excess") for b in range(C.N_BINS)],
                z=[g[f"bin{b + 1}"].get("z") for b in range(C.N_BINS)], D=g["D"].get("excess"), B=g["B"].get("excess"))


def main():
    d = C.build()
    out = dict(prereg="scripts97/PREREG97_CLOSURE_DISTANCE.md", build_stats=d["stats"])
    base = C.prepare(d["recs"])
    eff, mu = C.adjust(base)
    out["n_records"] = dict(collections.Counter(r["type"] for r in base))
    out["kerning_model"] = dict(mu=mu, n_left=len(eff["left"]), n_right=len(eff["right"]), n_page=len(eff["page"]),
                                sd_left=float(np.std(list(eff["left"].values()))), sd_right=float(np.std(list(eff["right"].values()))),
                                sd_page=float(np.std(list(eff["page"].values()))))
    log("primary", out["n_records"])
    res = C.analyse(base, n_perm=1000, n_boot=1000, n_boot_perm=20, n_point_perm=200)
    out["primary"] = res
    out["primary_verdict"] = C.verdict(res)
    log("primary done", summary(res), out["primary_verdict"]["D"], out["primary_verdict"]["B"], out["primary_verdict"]["closure"])
    bif, _ = lib78.bifolium_map(sorted({r["page"] for r in base}))
    out["bifolium"] = C.analyse(base, n_perm=1000, group_of=bif, do_boot=False)
    log("bifolium", summary(out["bifolium"]))
    # U descriptive (text-free width, adjusted with the S model)
    U = C.prepare(d["recs"], drop_types=())
    U = [r for r in U if r["type"] == "U"]
    for r in U:
        r["xa"] = r["x"] - sum(eff[o].get(r[o], 0.0) for o in eff)
    Cu = C.Codes(U)
    pg = {p: i for i, p in enumerate(sorted({r["page"] for r in U}))}
    out["U"] = dict(C.excess(Cu, np.arange(len(U)), np.array([pg[r["page"]] for r in U]), 1000, np.random.default_rng(971)),
                    mean_xa=float(np.mean([r["xa"] for r in U])))
    sec = {}
    # 1 span measure (all 242 D)
    sp = C.prepare(d["recs"], measure="span")
    C.adjust(sp)
    r1 = C.analyse(sp, n_perm=500, n_boot=300, n_boot_perm=20, n_point_perm=100)
    sec["1_span"] = dict(res=r1, verdict=C.verdict(r1))
    log("span", summary(r1), sec["1_span"]["verdict"]["closure"])
    # 2 anchored S only
    an = [dict(r) for r in base if r["type"] != "S" or r["anch"]]
    r2 = C.analyse(an, n_perm=500, n_boot=300, n_boot_perm=20, n_point_perm=100)
    sec["2_anchored"] = dict(res=r2, verdict=C.verdict(r2))
    log("anchored", summary(r2), sec["2_anchored"]["verdict"]["closure"])
    # 3 undecorated
    und = [dict(r) for r in base if not (r["right"] in C.EDGE_RIGHT or r["left"] in C.EDGE_LEFT)]
    r3 = C.analyse(und, n_perm=500, n_boot=300, n_boot_perm=20, n_point_perm=100)
    sec["3_undecorated"] = dict(res=r3, verdict=C.verdict(r3), n=dict(collections.Counter(r["type"] for r in und)))
    log("undecorated", summary(r3), sec["3_undecorated"]["verdict"]["closure"])
    # 4 collider-aware raw bins (raw text-free width)
    sec["4_collider_raw_bins"] = C.collider_bins(base, eff, 500, 974)
    log("collider", [round(x, 3) for x in sec["4_collider_raw_bins"]["excess"]])
    # 5 pitch: inside the primary boot (B_delta_m1_pitch)
    sec["5_pitch"] = dict(B_pitch_median=res["x"]["B_pitch_median"], B_delta_m1_pitch=res["boot"].get("B_delta_m1_pitch"),
                          m1_pred_at_pitch=res["pred"]["B"].get("m1_pitch"))
    # 6 all 242 D (dtD where found, otherwise the round-81 span) against F
    dall = []
    for r in d["recs"]:
        if r["type"] != "D" or r["joined"]:
            continue
        q = dict(r)
        q["x"] = r["dtD"] if r.get("dtD") is not None else r["d"]
        q["xa"] = q["x"] - sum(eff[o].get(q[o], 0.0) for o in eff)
        dall.append(q)
    r6 = C.analyse([r for r in base if r["type"] != "D"] + dall, n_perm=500, n_boot=300, n_boot_perm=20, n_point_perm=100)
    sec["6_D_all"] = dict(n=len(dall), D=r6["full"]["G"]["D"], D_minus_far=r6["boot"].get("D_minus_far"),
                          D_minus_matched=r6["boot"].get("D_minus_matched"), verdict=C.verdict(r6))
    log("D_all", sec["6_D_all"]["D"].get("excess"), sec["6_D_all"]["verdict"]["D"])
    # 8 pilot replication: terciles of the raw round-81 gap, anchored S
    S = [r for r in d["recs"] if r["type"] == "S" and r["anch"] and not r["joined"]]
    g = np.array([r["g81"] for r in S]); q = np.quantile(g, [1 / 3, 2 / 3])
    Cs = C.Codes(S)
    pgs = {p: i for i, p in enumerate(sorted({r["page"] for r in S}))}
    gp = np.array([pgs[r["page"]] for r in S])
    rng = np.random.default_rng(81)
    rep = {}
    for tag, sel in (("narrow", g <= q[0]), ("middle", (g > q[0]) & (g <= q[1])), ("wide", g > q[1])):
        idx = np.where(sel)[0]
        rep[tag] = dict(C.excess(Cs, idx, gp[idx], 300, rng), median_gap=float(np.median(g[sel])))
    sec["8_pilot_replication"] = rep
    log("pilot replication", {k: (v["n"], round(v["excess"], 3), round(v["z"], 1)) for k, v in rep.items()})
    out["secondary"] = sec
    C.jdump(out, C.RES / "voynich.json")
    log("done")


if __name__ == "__main__":
    main()
