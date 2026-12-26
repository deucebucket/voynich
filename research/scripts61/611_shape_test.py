#!/usr/bin/env python3
"""Round 61 step 2 (PREREG61 section 1): remainders vs v2 masters (round-45 metric, 8 orientations); P1/P2 with Holm,
secondary splits, synthetic-composite controls, descriptive tables, f66r column, and the exploratory f57v ring-3 add-on.
Writes results61/shape_test.json, results61/controls_shape.json, results61/f57v_ring.json, results61/dist.npz.  CPU only."""
import json, sys, time
from collections import Counter
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61 as L

T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)
B = 10000; SEED = 6102


def unpack(shapes, bits):
    flat = np.unpackbits(bits)
    out, k = [], 0
    for h, w in shapes:
        if h == 0: out.append(None); continue
        out.append(flat[k:k + h * w].reshape(h, w).astype(bool)); k += h * w
    return out


def load():
    z = np.load(L.OUT / "remainders.npz")
    meta = json.load(open(L.OUT / "crops_meta.json"))["items"]
    return meta, unpack(z["ms"], z["mb"]), unpack(z["rs"], z["rb"]), unpack(z["ss"], z["sb"])


def perm(a, b, rng, B=B):
    """one-sided: mean(a) lower than mean(b).  returns dict with obs diff, null mean, sd, z, ratio, p."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    obs = a.mean() - b.mean()
    pool = np.concatenate([a, b]); n = len(a)
    nd = np.empty(B)
    for i in range(B):
        p = rng.permutation(pool); nd[i] = p[:n].mean() - p[n:].mean()
    return dict(n_a=int(len(a)), n_b=int(len(b)), mean_a=float(a.mean()), mean_b=float(b.mean()), diff=float(obs),
                null_mean=float(nd.mean()), null_sd=float(nd.std()), z=float((obs - nd.mean()) / (nd.std() + 1e-12)),
                ratio=float(a.mean() / b.mean()) if b.mean() else None, p=float((1 + (nd <= obs).sum()) / (B + 1)), B=B)


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj.tolist()


def main():
    meta, masks, rems, rems_sb = load()
    M = L.masters(); names = [m["name"] for m in M]
    db = L.MasterDB(M); log("masters", len(names))
    ix = {n: i for i, n in enumerate(names)}
    nM = len(names)
    D = np.full((len(meta), nM), np.nan, np.float32); Dsb = np.full_like(D, np.nan); Dfull = np.full_like(D, np.nan)
    for i, it in enumerate(meta):
        if rems[i] is not None:
            v = db.d8(rems[i]); D[i] = v if v is not None else np.nan
        if rems_sb[i] is not None and it["group"] in ("gallows", "null", "synthetic_d", "synthetic_o"):
            v = db.d8(rems_sb[i]); Dsb[i] = v if v is not None else np.nan
        if masks[i] is not None and it["group"] in ("f66r_column", "f57v_ring"):
            v = db.d8(masks[i]); Dfull[i] = v if v is not None else np.nan
    log("distances")
    np.savez_compressed(L.OUT / "dist.npz", D=D, Dsb=Dsb, Dfull=Dfull, names=np.array(names))

    def S(Drow, name):
        j = ix[name]; others = np.delete(Drow, j)
        return float((others < Drow[j]).mean())

    def rows(pred, DD=D):
        return [i for i, it in enumerate(meta) if pred(it) and not np.isnan(DD[i]).any()]

    def sd(idx, DD=D, name="d"): return [S(DD[i], name) for i in idx]

    def nearest_table(idx, DD=D, k=10):
        c = Counter(names[int(np.argmin(DD[i]))] for i in idx)
        return [[n, v, round(v / max(1, len(idx)), 3)] for n, v in c.most_common(k)]

    G = lambda u: (lambda it: it["group"] == "gallows" and it["unit"] in u and it["status"] == "ok")
    FP, KT = rows(G(("f", "p"))), rows(G(("k", "t")))
    NUL = rows(lambda it: it["group"] == "null" and it["status"] == "ok")
    SYd = rows(lambda it: it["group"] == "synthetic_d" and it["status"] == "ok")
    SYo = rows(lambda it: it["group"] == "synthetic_o" and it["status"] == "ok")
    rng = np.random.default_rng(SEED)

    # ---------------- status counts
    status = Counter((it["group"], it.get("unit", it.get("core", it.get("code", ""))), it["status"]) for it in meta)
    status = {"|".join(k): v for k, v in sorted(status.items())}

    # ---------------- controls
    nd_syn = np.mean([names[int(np.argmin(D[i]))] == "d" for i in SYd])
    ctrl = dict(
        synthetic_d=dict(n_built=sum(it["group"] == "synthetic_d" for it in meta), n_ok=len(SYd), frac_nearest_d=float(nd_syn),
                         median_S_d=float(np.median(sd(SYd))), mean_S_d=float(np.mean(sd(SYd))),
                         by_kind={k: dict(n=len(ii), frac_nearest_d=float(np.mean([names[int(np.argmin(D[i]))] == "d" for i in ii])) if ii else None,
                                          median_S_d=float(np.median(sd(ii))) if ii else None)
                                  for k in ("bar", "hook") for ii in [[i for i in SYd if meta[i]["kind"] == k]]},
                         nearest=nearest_table(SYd), vs_kt=perm(sd(SYd), sd(KT), rng)),
        synthetic_o=dict(n_ok=len(SYo), median_S_o=float(np.median(sd(SYo, name="o"))), median_S_d=float(np.median(sd(SYo))),
                         frac_nearest_o=float(np.mean([names[int(np.argmin(D[i]))] == "o" for i in SYo])), nearest=nearest_table(SYo)),
        kt_vs_null=perm(sd(KT), sd(NUL), np.random.default_rng(SEED + 1)),
    )
    c = ctrl["synthetic_d"]
    ctrl["positive_pass"] = bool(c["frac_nearest_d"] >= 0.40 and c["median_S_d"] <= 0.10 and c["vs_kt"]["p"] < 0.001)
    ctrl["specificity_pass"] = bool(ctrl["synthetic_o"]["median_S_o"] < ctrl["synthetic_o"]["median_S_d"])
    ctrl["test1_interpretable"] = ctrl["positive_pass"] and ctrl["specificity_pass"]
    json.dump(ctrl, open(L.OUT / "controls_shape.json", "w"), indent=1)
    log("controls", ctrl["positive_pass"], ctrl["specificity_pass"], c["frac_nearest_d"], c["median_S_d"])

    # ---------------- primary
    P1 = perm(sd(FP), sd(KT), rng); P2 = perm(sd(FP), sd(NUL), rng)
    hp = holm([P1["p"], P2["p"]]); P1["p_holm"], P2["p_holm"] = hp
    nfp = nearest_table(FP)
    # ---------------- secondary
    sec = {}
    sec["f_only_vs_kt"] = perm(sd(rows(G(("f",)))), sd(KT), rng)
    sec["p_only_vs_kt"] = perm(sd(rows(G(("p",)))), sd(KT), rng)
    flat = rows(lambda it: G(("f", "p"))(it) and it["style"] in ("flat", "both"))
    hook = rows(lambda it: G(("f", "p"))(it) and it["style"] in ("hook", "both"))
    if len(flat) >= 3: sec["flat_vs_kt"] = perm(sd(flat), sd(KT), rng)
    if len(hook) >= 3: sec["hook_vs_kt"] = perm(sd(hook), sd(KT), rng)
    for code in ("g", "j"):
        ii = rows(lambda it, c=code: G(("p",))(it) and it["v101"] == c)
        if len(ii) >= 3: sec["p_v101_%s_vs_kt" % code] = perm(sd(ii), sd(KT), rng)
    for h in ("1", "2", "3", "5"):
        a = rows(lambda it, h=h: G(("f", "p"))(it) and it["hand"] == h)
        b = rows(lambda it, h=h: G(("k", "t"))(it) and it["hand"] == h)
        if len(a) >= 10 and len(b) >= 10: sec["hand%s_vs_kt_same_hand" % h] = perm(sd(a), sd(b), rng)
    Gs = lambda u: (lambda it: it["group"] == "gallows" and it["unit"] in u and it["status_staff_only"] == "ok")
    FPs, KTs = rows(Gs(("f", "p")), Dsb), rows(Gs(("k", "t")), Dsb)
    NULs = rows(lambda it: it["group"] == "null" and it["status_staff_only"] == "ok", Dsb)
    sec["staff_only_P1"] = perm(sd(FPs, Dsb), sd(KTs, Dsb), rng)
    sec["staff_only_P2"] = perm(sd(FPs, Dsb), sd(NULs, Dsb), rng)
    keys = list(sec); hs = holm([sec[k]["p"] for k in keys])
    for k, h in zip(keys, hs): sec[k]["p_holm"] = h

    spec = {}
    for nm, idx in (("f/p", FP), ("k/t", KT), ("null", NUL), ("synthetic_d", SYd), ("synthetic_o", SYo), ("flat", flat), ("hook", hook)):
        spec[nm] = {x: (float(np.mean(sd(idx, name=x))) if idx else None) for x in ("d", "o", "a", "y", "s")}
        spec[nm]["n"] = len(idx)
    near = {nm: nearest_table(idx) for nm, idx in (("f/p", FP), ("k/t", KT), ("null", NUL), ("flat", flat), ("hook", hook))}
    near["f_only"] = nearest_table(rows(G(("f",)))); near["p_only"] = nearest_table(rows(G(("p",))))

    f66 = []
    for i, it in enumerate(meta):
        if it["group"] != "f66r_column": continue
        r = dict(id=it["id"], status=it["status"], n_stems=it["n_stems"])
        if not np.isnan(D[i]).any():
            o = np.argsort(D[i])[:5]; r.update(nearest5=[[names[j], round(float(D[i][j]), 3)] for j in o], S_d=S(D[i], "d"))
        f66.append(r)

    top_fp = nfp[0][0] if nfp else None
    p1, p2 = P1["p_holm"] < 0.05, P2["p_holm"] < 0.05
    if not ctrl["test1_interpretable"]: verdict = "not interpretable (control failed)"
    elif p1 and p2 and top_fp == "d": verdict = "supports d-composite at shape level"
    elif not p1 and not p2: verdict = "not supported"
    else: verdict = "partial"
    out = dict(n_masters=nM, masters=names, status_counts=status, P1_fp_vs_kt=P1, P2_fp_vs_null=P2, verdict=verdict,
               most_frequent_nearest_fp=top_fp, nearest=near, specificity_mean_S=spec, secondary=sec, f66r_column=f66,
               n=dict(fp=len(FP), kt=len(KT), null=len(NUL), flat=len(flat), hook=len(hook)))
    json.dump(out, open(L.OUT / "shape_test.json", "w"), indent=1)
    log("P1", P1, "P2", P2, verdict)

    # ---------------- exploratory: f57v ring 3 (coordinator request after the prereg merged)
    ring = [(i, it) for i, it in enumerate(meta) if it["group"] == "f57v_ring" and masks[i] is not None]
    by_rep = {}
    for i, it in ring:
        if it["repeat"] is None: continue
        by_rep.setdefault(it["repeat"], {})[it["seq_index"]] = i
    rres = []
    for rep, pos in sorted(by_rep.items()):
        tgt_idx = sorted(pos)
        rdb = L.MasterDB([dict(name="%d:%s" % (s, meta[pos[s]]["code"]), mask=masks[pos[s]]) for s in tgt_idx])
        for s in (2, 7, 8):
            if s not in pos: continue
            i = pos[s]; it = meta[i]
            r = dict(repeat=rep, position=s + 1, code=it["code"], status=it["status"], n_stems=it["n_stems"])
            for lab, sh in (("remainder", rems[i]), ("whole", masks[i])):
                if sh is None: continue
                v = db.d8(sh)
                o = np.argsort(v)[:5]
                e = dict(nearest5_masters=[[names[j], round(float(v[j]), 3)] for j in o], S_d_master=S(v, "d"))
                w = rdb.d8(sh); rn = rdb.names
                keep = [k for k, n in enumerate(rn) if int(n.split(":")[0]) != s]
                order = sorted(keep, key=lambda k: w[k])
                dpos = [k for k in keep if rn[k].endswith(":d")]
                e["ring_nearest5"] = [[rn[k], round(float(w[k]), 3)] for k in order[:5]]
                e["rank_of_same_ring_d"] = (order.index(dpos[0]) + 1) if dpos else None
                e["n_ring_targets"] = len(keep)
                r[lab] = e
            rres.append(r)
    json.dump(dict(note="EXPLORATORY (requested after PREREG61 was merged): f57v ring 3, positions 3 (d), 8 (m), 9 (f), each repeat; "
                        "remainder = preregistered staff/bar removal; 'whole' = the sign without removal; ring targets = the other signs of the same repeat (8 orientations).",
                   rows=rres), open(L.OUT / "f57v_ring.json", "w"), indent=1)
    log("ring rows", len(rres))


if __name__ == "__main__":
    main()
