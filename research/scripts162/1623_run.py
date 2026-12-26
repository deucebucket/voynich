#!/usr/bin/env python3
"""Round 162 (Proposal U) runner.  Prereg: scripts162/PREREG162_PROPOSAL_U_RUNON_VERSE_REAL_LAYOUT.md

    python3 scripts162/1623_run.py controls   -> results162/controls_162.json  (no Voynich number)
    python3 scripts162/1623_run.py eval       -> results162/eval_162.json      (refuses arms whose gates failed)
"""
import collections, json, math, pathlib, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common162 as C  # noqa: E402

L = C.load_L()
import common80 as C80  # noqa: E402
import common82 as C82  # noqa: E402
import common86 as C86  # noqa: E402

B = 60
CAP = 60
NNULL = 30
METRICS = ("CONT", "JOIN", "EDGE")
LOG = open(C.RES / "run1623_log.txt", "a")


def log(*a):
    s = time.strftime("%H:%M:%S") + " " + " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


# ------------------------------------------------------------------ Arm 1 helpers
def blocks_of(recs, seed, cap=CAP):
    blocks = C.make_blocks(recs, B)
    if len(blocks) > cap:
        keep = sorted({int(round(x)) for x in np.linspace(0, len(blocks) - 1, cap)})
        blocks = [blocks[i] for i in keep]
    rng = np.random.default_rng(seed)
    allset = range(len(recs))
    out = []
    for bi, idx in enumerate(blocks):
        s = set(idx)
        m = C.Model(recs, [i for i in allset if i not in s])
        r = C.block_metrics(recs, idx, m, rng, n_null=NNULL)
        r["block"] = bi
        out.append(r)
    return out


def col(res, k):
    return np.array([r.get(k, np.nan) if r.get(k) is not None else np.nan for r in res], float)


def summary(res):
    out = {"n_blocks": len(res)}
    for k in METRICS + ("CAD", "JOIN_z", "gain_wl", "gain_br", "EDGE_s", "EDGE_e", "JOIN_obs"):
        v = col(res, k)
        v = v[np.isfinite(v)]
        out[k] = {"mean": float(v.mean()) if len(v) else None, "sd": float(v.std(ddof=1)) if len(v) > 1 else None,
                  "n": len(v)}
    return out


def called(res, tau):
    return np.array([(r.get("JOIN_z", -9) >= 2.326) and (r.get("CAD", 0) >= tau) for r in res])


def diverge(a, b, n_perm, rng, metrics=METRICS):
    tests = {m: C.perm_test(col(a, m), col(b, m), n_perm, rng) for m in metrics}
    ph = C.holm({m: t["p"] for m, t in tests.items()})
    for m in tests:
        tests[m]["p_holm"] = ph[m]
    n_div = sum(ph[m] < 0.01 for m in metrics)
    return tests, n_div


def own_null(real_res, shuf_list):
    out = {}
    for m in METRICS + ("CAD",):
        obs = np.nanmean(col(real_res, m))
        nv = np.array([np.nanmean(col(s, m)) for s in shuf_list])
        mu, sd = float(nv.mean()), float(nv.std(ddof=1))
        out[m] = {"obs": float(obs), "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
                  "ratio": obs / mu if mu else None}
    return out


def load162():
    return json.load(open(C.DATA / "corpora162.json"))


def ref_records():
    out = {}
    bede = L.load_corpus("latin_bede", version="10b")
    out["bede_pseudo"] = C.tokens_to_records(bede, "bede")
    enc, _ = L.substitution_encrypt(bede, seed=1)
    out["bede_encrypted_pseudo"] = C.tokens_to_records(enc, "benc")
    dante = L.load_corpus("italian_dante", seg="natural", version="10b")
    for t in dante:
        t["pi"] = False
    recs = C.tokens_to_records(dante, "dante")
    prev = None
    for r in recs:                         # canto = unit: every verse line continues its canto
        r["par"] = r["pg"]
        r["adj"] = prev is not None and prev == r["pg"]
        prev = r["pg"]
    out["dante_lineated"] = recs
    gl = C82.make_gsc3rp(0.70, seed=0)
    g, prev = [], None
    for k, l in enumerate(gl):
        key = (l["pg"], l["par"])
        g.append({"src": "gsc3", "pg": f"gsc3|{l['pg']}", "par": f"gsc3|{l['par']}", "words": [list(w) for w in l["words"]],
                  "wid": list(range(len(l["words"]))), "adj": prev == key, "li": True, "lf": True, "gap": [],
                  "drop_inside": False})
        prev = key
    out["timm_gsc3"] = g
    return out


# ------------------------------------------------------------------ Arm 2 helpers
PAR_N_ACROSS = 535
BRK_N = 500


def par_pool_lines(D, blog):
    texts = sorted(k for k, v in blog["texts"].items() if v["medieval"] and v["pr_par_starts_at_line"] >= 30)
    lines, seg, prev_src = [], 0, None
    for r in D["PRA"]:
        if r["src"] not in texts:
            continue
        contiguous = (r["adj"] or r.get("par_start_here")) and r["src"] == prev_src
        if not contiguous:
            seg += 1
        lines.append({"pg": f"{r['pg']}#{seg}", "par": r["par"], "words": [list(w) for w in r["words"]],
                      "src": r["src"]})
        prev_src = r["src"]
    return texts, lines


KEYS = [f"{nm}_{f}" for nm in ("lag1", "across") for f in (C82.F_LEX, C82.F_ED1, C82.F_ONE)]


def page_sums(lines, seed, n_null=200):
    prep, _, _ = C82.prepare(lines, "pg")
    rng = np.random.default_rng(seed)
    out = []
    for b in prep:
        P = C82.perms(b["cls"], n_null, rng)
        s = C82.block_sums(b, P)
        out.append({"key": b["key"], "n_across": len(b["across"]), "n_lag1": len(b["lag1"]),
                    "S": np.array([s[k] for k in KEYS]), "b": b})
    return out


def pardrop(S):
    """common82.measure's PARDROP for LEX and ED1 from summed arrays S[KEYS]."""
    T = dict(zip(KEYS, S))
    np1 = T[f"lag1_{C82.F_ONE}"]
    na = T[f"across_{C82.F_ONE}"]
    out = {"n_lag1": int(np1[0]), "n_across": int(na[0])}
    for fi, nm in ((C82.F_LEX, "LEX"), (C82.F_ED1, "ED1")):
        w = T[f"lag1_{fi}"] / np.maximum(np1, 1)
        a = T[f"across_{fi}"] / np.maximum(na, 1)
        mw, ma = w[1:].mean(), a[1:].mean()
        if mw > 0 and ma > 0 and na[0] > 0:
            d = (w / mw) - (a / ma)
            z = C82.zstat(d[0], d[1:])
            out[nm] = {"z": z["z"], "within_ratio": float(w[0] / mw), "across_ratio": float(a[0] / ma),
                       "within_z": C82.zstat(w[0], w[1:])["z"], "across_z": C82.zstat(a[0], a[1:])["z"]}
        else:
            out[nm] = {"z": None}
    zs = [out[k]["z"] for k in ("LEX", "ED1") if out[k]["z"] is not None and np.isfinite(out[k]["z"])]
    out["max_z"] = max(zs) if zs else None
    return out


def boot_pages(ps, need_key, need, rng):
    pick = []
    tot = 0
    while tot < need:
        j = int(rng.integers(len(ps)))
        pick.append(j)
        tot += ps[j][need_key]
    return pick


def lean_sums(b, P):
    """Exactly common82.block_sums restricted to the six KEYS (lag1/across x LEX, ED1, ONE)."""
    M, S1, rows = b["M"], P.shape[0], {}
    for nm in ("lag1", "across"):
        pr = b[nm]
        if pr:
            A = np.array([p[0] for p in pr]); B_ = np.array([p[1] for p in pr])
            v = M[:, P[:, A], P[:, B_]].sum(2)
        else:
            v = np.zeros((C82.NF, S1))
        for f in (C82.F_LEX, C82.F_ED1, C82.F_ONE):
            rows[f"{nm}_{f}"] = v[f]
    return np.array([rows[k] for k in KEYS])


def relabel_sums(p, rng, n_null=200, lean=False):
    b = dict(p["b"])
    pairs = b["lag1"] + b["across"]
    k = len(b["across"])
    if k == 0 or not pairs:
        return p["S"]
    sel = set(rng.choice(len(pairs), size=k, replace=False).tolist())
    b["across"] = [pr for i, pr in enumerate(pairs) if i in sel]
    b["lag1"] = [pr for i, pr in enumerate(pairs) if i not in sel]
    P = C82.perms(b["cls"], n_null, rng)
    if lean:
        return lean_sums(b, P)
    s = C82.block_sums(b, P)
    return np.array([s[k_] for k_ in KEYS])


def engine_records(lines_recs):
    """R86-format junction records from records with words; brk = adj consecutive records."""
    recs = []
    for i, r in enumerate(lines_recs):
        w = [tuple(x) for x in r["words"]]
        for k in range(1, len(w)):
            recs.append({"type": "wl", "A": (w[k - 1],), "B": (w[k],), "pg": r["pg"]})
        if i > 0 and r["adj"] and lines_recs[i - 1]["words"] and w:
            recs.append({"type": "brk", "A": (tuple(lines_recs[i - 1]["words"][-1]),), "B": (w[0],), "pg": r["pg"]})
    return recs


# ------------------------------------------------------------------ controls
def run_controls():
    t0 = time.time()
    D = load162()
    blog = json.load(open(C.RES / "build_log162.json"))
    out = {"prereg": "scripts162/PREREG162_PROPOSAL_U_RUNON_VERSE_REAL_LAYOUT.md", "B": B}
    # ---------------- Arm 1
    res = {}
    for k, seed in (("RV", 16200), ("LV", 16201), ("PR", 16202), ("ABD", 16203)):
        res[k] = blocks_of(D[k], seed)
        log("arm1", k, len(res[k]), "blocks")
    if len(res["RV"]) < 30:
        log("RV blocks < 30 at B=60 (prereg: B=40)")
    refs = ref_records()
    for k, recs in refs.items():
        res[k] = blocks_of(recs, 16204)
        log("arm1 ref", k, len(res[k]))
    rng = np.random.default_rng(16205)
    fit = lambda r: [x for x in r if x["block"] % 2 == 1]   # noqa: E731
    ev = lambda r: [x for x in r if x["block"] % 2 == 0]    # noqa: E731
    tau = 0.5 * (np.nanmedian(col(fit(res["RV"]), "CAD")) + np.nanmedian(col(fit(res["PR"]), "CAD")))
    g1 = C.perm_test(col(res["LV"], "JOIN"), col(res["RV"], "JOIN"), 10000, rng)
    g2 = C.perm_test(col(res["PR"], "CAD"), col(res["RV"], "CAD"), 10000, rng)
    gh = C.holm({"JOIN_RV_vs_LV": g1["p"], "CAD_RV_vs_PR": g2["p"]})
    power = float(called(ev(res["RV"]), tau).mean())
    fp_lv = float(called(ev(res["LV"]), tau).mean())
    fp_pr = float(called(ev(res["PR"]), tau).mean())
    pc_rv = {"tau": tau, "JOIN_RV_vs_LV": dict(g1, p_holm=gh["JOIN_RV_vs_LV"]),
             "CAD_RV_vs_PR": dict(g2, p_holm=gh["CAD_RV_vs_PR"]),
             "power_RV_eval": power, "called_LV_eval": fp_lv, "called_PR_eval": fp_pr,
             "n_eval": {"RV": len(ev(res["RV"])), "LV": len(ev(res["LV"])), "PR": len(ev(res["PR"]))}}
    pc_rv["pass"] = bool(g1["diff"] > 0 and g2["diff"] > 0 and gh["JOIN_RV_vs_LV"] < 0.01 and gh["CAD_RV_vs_PR"] < 0.01
                         and power >= 0.80 and fp_lv <= 0.20 and fp_pr <= 0.20)
    log("PC-RUNON-VERSE", json.dumps(C.clean({k: v for k, v in pc_rv.items() if not isinstance(v, dict)})))
    # shuffles
    tok_sh, line_sh = [], []
    for s in range(NNULL):
        r1 = np.random.default_rng(16210 + s)
        tok_sh.append(blocks_of(C.shuffle_tokens_within_page(D["RV"], r1), 16300 + s))
        r2 = np.random.default_rng(16250 + s)
        line_sh.append(blocks_of(C.shuffle_lines_within_page(D["RV"], r2), 16400 + s))
    log("shuffles done")
    fpr_tok = float(np.mean(np.concatenate([called(ev(x), tau) for x in tok_sh])))
    fpr_line = float(np.mean(np.concatenate([called(ev(x), tau) for x in line_sh])))
    nc_shuf = {"token_shuffled_called": fpr_tok, "line_shuffled_called": fpr_line,
               "pass": bool(fpr_tok <= 0.05 and fpr_line <= 0.05)}
    log("NC-SHUF", nc_shuf)
    rng2 = np.random.default_rng(16206)
    closed = []
    for x in line_sh:
        _, nd = diverge(res["RV"], x, 2000, rng2)
        closed.append(nd >= 2)
    pc_closed = {"power": float(np.mean(closed)), "pass": bool(np.mean(closed) >= 0.80)}
    split = []
    for s in range(NNULL):
        r3 = np.random.default_rng(16500 + s)
        perm = r3.permutation(len(res["RV"]))
        h = len(perm) // 2
        a = [res["RV"][i] for i in perm[:h]]
        b = [res["RV"][i] for i in perm[h:]]
        _, nd = diverge(a, b, 2000, rng2)
        split.append(nd >= 2)
    nc_split = {"fpr": float(np.mean(split)), "pass": bool(np.mean(split) <= 0.05)}
    log("PC-CLOSED", pc_closed, "NC-SPLIT", nc_split)
    arm1_pass = pc_rv["pass"] and nc_shuf["pass"] and pc_closed["pass"] and nc_split["pass"]
    out["arm1"] = {"summary": {k: summary(v) for k, v in res.items()},
                   "blocks": {k: res[k] for k in ("RV", "LV", "PR", "ABD")},
                   "PC_RUNON_VERSE": pc_rv, "NC_SHUF": nc_shuf, "PC_CLOSED": pc_closed, "NC_SPLIT": nc_split,
                   "RV_own_shuffle_null": own_null(res["RV"], tok_sh),
                   "RV_vs_refs_z": {k: {m: (summary(res[k])[m]["mean"] - summary(res["RV"])[m]["mean"])
                                        / summary(res["RV"])[m]["sd"] if summary(res[k])[m]["mean"] is not None else None
                                        for m in METRICS + ("CAD",)} for k in res if k != "RV"},
                   "gates_pass": bool(arm1_pass)}
    log("ARM1 gates", arm1_pass)
    C.jdump(out, C.RES / "controls_162.json")
    # ---------------- Arm 2: PAR
    texts, plines = par_pool_lines(D, blog)
    log("PAR pool", len(texts), "texts", len(plines), "lines")
    ps = page_sums(plines, 16220)
    tot_across = sum(p["n_across"] for p in ps)
    log("PAR pages", len(ps), "across", tot_across, f"{time.time() - t0:.0f}s")
    rngp = np.random.default_rng(16220)
    pc_par, nc_par = [], []
    for s in range(NNULL):
        pick = boot_pages(ps, "n_across", PAR_N_ACROSS, rngp)
        pc_par.append(pardrop(sum(ps[j]["S"] for j in pick)))
        nc_par.append(pardrop(sum(relabel_sums(ps[j], rngp) for j in pick)))
    det = [p["max_z"] is not None and p["max_z"] >= 1.96 for p in pc_par]
    ndet = [p["max_z"] is not None and p["max_z"] >= 1.96 for p in nc_par]
    full = pardrop(sum(p["S"] for p in ps))
    par = {"texts": texts, "n_lines": len(plines), "n_pages": len(ps), "n_across_pool": tot_across,
           "pool_full": full, "PC_PAR_power": float(np.mean(det)), "NC_PAR_fpr": float(np.mean(ndet)),
           "PC_blocks": pc_par, "NC_blocks": nc_par,
           "ratio_dist": {"within_over_across_LEX": [p["LEX"].get("within_ratio", np.nan) / p["LEX"]["across_ratio"]
                                                      if p["LEX"].get("across_ratio") else None for p in pc_par],
                          "within_over_across_ED1": [p["ED1"].get("within_ratio", np.nan) / p["ED1"]["across_ratio"]
                                                      if p["ED1"].get("across_ratio") else None for p in pc_par]}}
    par["pass"] = bool(par["PC_PAR_power"] >= 0.80 and par["NC_PAR_fpr"] <= 0.05)
    log("PAR", par["PC_PAR_power"], par["NC_PAR_fpr"], par["pass"])
    # ---------------- Arm 2: BRK
    brecs_src = [r for r in D["PRA"] if r["src"] in texts] + D["ABD"]
    er = engine_records(brecs_src)
    brk_idx = [i for i, r in enumerate(er) if r["type"] == "brk"]
    bypg = collections.defaultdict(list)
    for i in brk_idx:
        bypg[er[i]["pg"]].append(i)
    pgs = sorted(bypg)
    rngb = np.random.default_rng(16221)
    blocks = []
    for s in range(NNULL):
        pick, tot = [], 0
        seen = set()
        while tot < BRK_N:
            pg = pgs[int(rngb.integers(len(pgs)))]
            if pg in seen:
                continue
            seen.add(pg)
            pick += bypg[pg]
            tot += len(bypg[pg])
        blocks.append(pick)
    # NC: cross-page re-pairing records appended before building the engine
    nc_sets = []
    for s, pick in enumerate(blocks):
        S = []
        for i in pick:
            while True:
                j = pick[int(rngb.integers(len(pick)))]
                if er[j]["pg"] != er[i]["pg"]:
                    break
            er.append({"type": "brk", "A": er[i]["A"], "B": er[j]["B"], "pg": er[i]["pg"]})
            S.append(len(er) - 1)
        nc_sets.append(S)
    eng = C86.Engine(er)
    log("BRK engine", len(er), "records", f"{time.time() - t0:.0f}s")
    pcb, ncb = [], []
    for s in range(NNULL):
        pcb.append(eng.test(blocks[s], 200, 16600 + s))
        ncb.append(eng.test(nc_sets[s], 200, 16700 + s))
    d1 = [x["G"]["z"] >= 1.96 or x["W"]["z"] >= 1.96 for x in pcb]
    d0 = [x["G"]["z"] >= 1.96 or x["W"]["z"] >= 1.96 for x in ncb]
    wl_idx = [i for i, r in enumerate(er) if r["type"] == "wl"]
    rr = np.random.default_rng(16222)
    wl_ref = eng.test(sorted(rr.choice(wl_idx, size=min(20000, len(wl_idx)), replace=False).tolist()), 200, 16800)
    brk = {"n_brk_pool": len(brk_idx), "n_pages": len(pgs), "PC_BRK_power": float(np.mean(d1)),
           "NC_BRK_fpr": float(np.mean(d0)), "PC_blocks": pcb, "NC_blocks": ncb, "wl_reference": wl_ref}
    brk["pass"] = bool(brk["PC_BRK_power"] >= 0.80 and brk["NC_BRK_fpr"] <= 0.05)
    log("BRK", brk["PC_BRK_power"], brk["NC_BRK_fpr"], brk["pass"])
    gap = {"n_real_line_internal_gaps": blog["sets"]["PRA"]["h_gaps"] + blog["sets"]["ABD"]["h_gaps"],
           "needed": 30, "status": "DEFERRED"}
    out["arm2"] = {"PAR": par, "BRK": brk, "GAP": gap}
    C.jdump(out, C.RES / "controls_162.json")
    log("controls written", f"{time.time() - t0:.0f}s")


# ------------------------------------------------------------------ Addendum A: Arm 2 recalibration
PAR_Z_A = 2.576          # each of LEX / ED1 one-sided alpha 0.005 (family <= 0.01)
BRK_P_A = 0.005          # Engine empirical permutation p (200 perms -> needs count 0), G or W
N_PC_A, N_NC_A = 30, 200


def brk_blocks(er, bypg, pgs, rng, n):
    blocks = []
    for _ in range(n):
        pick, tot, seen = [], 0, set()
        while tot < BRK_N:
            pg = pgs[int(rng.integers(len(pgs)))]
            if pg in seen:
                continue
            seen.add(pg)
            pick += bypg[pg]
            tot += len(bypg[pg])
        blocks.append(pick)
    return blocks


def run_controls_addA():
    t0 = time.time()
    D = load162()
    blog = json.load(open(C.RES / "build_log162.json"))
    out = {"addendum": "scripts162/PREREG162_ADDENDUM_A.md", "PAR_Z": PAR_Z_A, "BRK_P": BRK_P_A,
           "n_pc": N_PC_A, "n_nc": N_NC_A}
    texts, plines = par_pool_lines(D, blog)
    ps = page_sums(plines, 16220)
    rng = np.random.default_rng(17220)
    pc, nc = [], []
    for s in range(N_PC_A):
        pick = boot_pages(ps, "n_across", PAR_N_ACROSS, rng)
        pc.append(pardrop(sum(ps[j]["S"] for j in pick)))
    for s in range(N_NC_A):
        pick = boot_pages(ps, "n_across", PAR_N_ACROSS, rng)
        nc.append(pardrop(sum(relabel_sums(ps[j], rng, lean=True) for j in pick)))
    det = [p["LEX"]["z"] is not None and (p["LEX"]["z"] >= PAR_Z_A or (p["ED1"]["z"] or -9) >= PAR_Z_A) for p in pc]
    ndet = [p["LEX"]["z"] is not None and (p["LEX"]["z"] >= PAR_Z_A or (p["ED1"]["z"] or -9) >= PAR_Z_A) for p in nc]
    par = {"PC_PAR_power": float(np.mean(det)), "NC_PAR_fpr": float(np.mean(ndet)),
           "PC_max_z": [p["max_z"] for p in pc], "NC_max_z": [p["max_z"] for p in nc],
           "ratio_dist": {"within_over_across_LEX": [p["LEX"]["within_ratio"] / p["LEX"]["across_ratio"] for p in pc],
                          "within_over_across_ED1": [p["ED1"]["within_ratio"] / p["ED1"]["across_ratio"] for p in pc]}}
    par["pass"] = bool(par["PC_PAR_power"] >= 0.80 and par["NC_PAR_fpr"] <= 0.05)
    log("addA PAR", par["PC_PAR_power"], par["NC_PAR_fpr"], par["pass"], f"{time.time() - t0:.0f}s")
    brecs_src = [r for r in D["PRA"] if r["src"] in texts] + D["ABD"]
    er = engine_records(brecs_src)
    bypg = collections.defaultdict(list)
    for i, r in enumerate(er):
        if r["type"] == "brk":
            bypg[r["pg"]].append(i)
    pgs = sorted(bypg)
    rngb = np.random.default_rng(17221)
    pcb_sets = brk_blocks(er, bypg, pgs, rngb, N_PC_A)
    ncb_src = brk_blocks(er, bypg, pgs, rngb, N_NC_A)
    nc_sets = []
    for pick in ncb_src:
        S = []
        for i in pick:
            while True:
                j = pick[int(rngb.integers(len(pick)))]
                if er[j]["pg"] != er[i]["pg"]:
                    break
            er.append({"type": "brk", "A": er[i]["A"], "B": er[j]["B"], "pg": er[i]["pg"]})
            S.append(len(er) - 1)
        nc_sets.append(S)
    eng = C86.Engine(er)
    pcb = [eng.test(S, 200, 17600 + k) for k, S in enumerate(pcb_sets)]
    ncb = [eng.test(S, 200, 17700 + k) for k, S in enumerate(nc_sets)]
    d1 = [min(x["G"]["p"], x["W"]["p"]) <= BRK_P_A for x in pcb]
    d0 = [min(x["G"]["p"], x["W"]["p"]) <= BRK_P_A for x in ncb]
    brk = {"PC_BRK_power": float(np.mean(d1)), "NC_BRK_fpr": float(np.mean(d0)),
           "PC_z": [(x["G"]["z"], x["W"]["z"]) for x in pcb], "NC_z": [(x["G"]["z"], x["W"]["z"]) for x in ncb],
           "PC_blocks": pcb}
    brk["pass"] = bool(brk["PC_BRK_power"] >= 0.80 and brk["NC_BRK_fpr"] <= 0.05)
    log("addA BRK", brk["PC_BRK_power"], brk["NC_BRK_fpr"], brk["pass"], f"{time.time() - t0:.0f}s")
    out["PAR"], out["BRK"] = par, brk
    C.jdump(out, C.RES / "controls_162_addA.json")


# ------------------------------------------------------------------ eval
def run_eval():
    ctl = json.load(open(C.RES / "controls_162.json"))
    out = {"controls_file": "results162/controls_162.json"}
    D = load162()
    voy = L.load_corpus("voynich_running", version="10b")
    # ---------------- Arm 1
    if not ctl["arm1"]["gates_pass"]:
        out["arm1"] = {"verdict": "INSTRUMENT_BLIND", "note": "Arm 1 gates failed; Voynich not evaluated"}
        log("arm1 refused (gates failed)")
    else:
        rv = ctl["arm1"]["blocks"]["RV"]
        rng = np.random.default_rng(16900)
        strata, tests_all = {}, {}
        for cu in ("A", "B"):
            recs = C.tokens_to_records(voy, "voy" + cu, keep=lambda t, cu=cu: t.get("cu") == cu)
            vb = blocks_of(recs, 16901, cap=10 ** 9)
            sh = [blocks_of(C.shuffle_tokens_within_page(recs, np.random.default_rng(16910 + s)), 16950 + s, cap=10 ** 9)
                  for s in range(NNULL)]
            tests = {m: C.perm_test(col(rv, m), col(vb, m), 10000, rng) for m in METRICS}
            strata[cu] = {"n_records": len(recs), "summary": summary(vb), "tests": tests,
                          "own_shuffle_null": own_null(vb, sh), "blocks": vb}
            for m in METRICS:
                tests_all[f"{cu}|{m}"] = tests[m]["p"]
            log("voynich", cu, len(vb), "blocks", {m: (round(tests[m]["mean_b"], 3), round(tests[m]["z"], 2)) for m in METRICS})
        ph = C.holm(tests_all)
        for k, p in ph.items():
            cu, m = k.split("|")
            strata[cu]["tests"][m]["p_holm"] = p
        ndiv = {cu: sum(strata[cu]["tests"][m]["p_holm"] < 0.01 for m in METRICS) for cu in ("A", "B")}
        within3 = all(abs(strata[cu]["tests"][m]["z"]) <= 3 for cu in ("A", "B") for m in METRICS)
        if ndiv["A"] >= 2 and ndiv["B"] >= 2:
            v = "RUNON_VERSE_FALSIFIED"
        elif within3:
            v = "RUNON_VERSE_COMPATIBLE"
        else:
            v = "RUNON_VERSE_MIXED"
        # required reference row: token-shuffled Voynich (whole running text, within page)
        allrecs = C.tokens_to_records(voy, "voy")
        shv = blocks_of(C.shuffle_tokens_within_page(allrecs, np.random.default_rng(20261126)), 16990)
        out["arm1"] = {"verdict": v, "n_divergent": ndiv, "strata": strata,
                       "ref_voynich_token_shuffled": summary(shv)}
        log("ARM1 verdict", v, ndiv)
    C.jdump(out, C.RES / "eval_162.json")
    # ---------------- Arm 2 (preregistered rule, and Addendum A recalibrated rule)
    a2 = ctl["arm2"]
    addp = C.RES / "controls_162_addA.json"
    aA = json.load(open(addp)) if addp.exists() else None
    res2 = {"GAP": {"verdict": "DEFERRED", "n_real_gaps": a2["GAP"]["n_real_line_internal_gaps"]}}
    need_par = a2["PAR"]["pass"] or (aA is not None and aA["PAR"]["pass"])
    need_brk = a2["BRK"]["pass"] or (aA is not None and aA["BRK"]["pass"])
    vp = tb = tw = None
    if need_par:
        vl = C80.lines_from_tokens(voy)
        vp = pardrop(sum(p["S"] for p in page_sums(vl, 16230)))
        log("PAR voynich", vp["max_z"], vp["LEX"].get("z"), vp["ED1"].get("z"))
    if need_brk:
        gaps, _ = C86.gap_map(voy)
        recs = C86.records(voy, gaps)
        eng = C86.Engine(recs)
        tb = eng.test([i for i, r in enumerate(recs) if r["type"] == "brk"], 200, 16240)
        tw = eng.test([i for i, r in enumerate(recs) if r["type"] == "wl"], 200, 16241)
        log("BRK voynich", tb["G"]["z"], tb["W"]["z"], tb["G"]["p"], tb["W"]["p"])

    def par_out(passed, ratio_src, zhi):
        if not passed:
            return {"label": "INSTRUMENT_BLIND"}
        mz = vp["max_z"]
        lab = ("PAR_NO_RESET_CERTIFIED" if mz is not None and mz < 1.645 else
               "PAR_RESET_PRESENT" if mz is not None and mz >= zhi else "PAR_UNDECIDED")
        rd = {}
        for nm in ("LEX", "ED1"):
            dist = np.array([x for x in ratio_src[f"within_over_across_{nm}"] if x is not None], float)
            vr = vp[nm]["within_ratio"] / vp[nm]["across_ratio"] if vp[nm].get("across_ratio") else None
            rd[nm] = {"voynich_within_over_across": vr, "real_mean": float(dist.mean()),
                      "real_sd": float(dist.std(ddof=1)), "real_min": float(dist.min()),
                      "z": (vr - dist.mean()) / dist.std(ddof=1) if vr is not None else None}
        return {"label": lab, "voynich": vp, "ratio_vs_real": rd}

    def brk_out(passed, real_blocks, hi):
        if not passed:
            return {"label": "INSTRUMENT_BLIND"}
        lab = ("C1_CLOSURE_CERTIFIED_VS_REAL" if tb["G"]["z"] < 1.645 and tb["W"]["z"] < 1.645 else
               "C1_CONTINUITY_PRESENT" if hi(tb) else "C1_UNDECIDED")
        realG = np.array([x["G"]["z"] for x in real_blocks])
        realW = np.array([x["W"]["z"] for x in real_blocks])
        realGr = np.array([x["G"]["ratio"] for x in real_blocks])
        realWr = np.array([x["W"]["ratio"] for x in real_blocks])
        return {"label": lab, "voynich_brk": tb, "voynich_wl": tw,
                "real_block": {"G_z_mean": float(realG.mean()), "G_z_min": float(realG.min()),
                               "W_z_mean": float(realW.mean()), "W_z_min": float(realW.min()),
                               "G_ratio_mean": float(realGr.mean()), "G_ratio_sd": float(realGr.std(ddof=1)),
                               "W_ratio_mean": float(realWr.mean()), "W_ratio_sd": float(realWr.std(ddof=1))}}
    res2["prereg"] = {"PAR": par_out(a2["PAR"]["pass"], a2["PAR"]["ratio_dist"], 1.96),
                      "BRK": brk_out(a2["BRK"]["pass"], a2["BRK"]["PC_blocks"],
                                     lambda t: t["G"]["z"] >= 1.96 or t["W"]["z"] >= 1.96)}
    npass = int(a2["PAR"]["pass"]) + int(a2["BRK"]["pass"])
    res2["prereg"]["verdict"] = ("REAL_LAYOUT_CERTIFIED" if npass == 2 else "REAL_LAYOUT_PARTIAL" if npass == 1
                                 else "INSTRUMENT_BLIND")
    if aA is not None:
        res2["addendumA"] = {"PAR": par_out(aA["PAR"]["pass"], aA["PAR"]["ratio_dist"], PAR_Z_A),
                             "BRK": brk_out(aA["BRK"]["pass"], aA["BRK"]["PC_blocks"],
                                            lambda t: min(t["G"]["p"], t["W"]["p"]) <= BRK_P_A)}
        npa = int(aA["PAR"]["pass"]) + int(aA["BRK"]["pass"])
        res2["addendumA"]["verdict"] = ("REAL_LAYOUT_CERTIFIED" if npa == 2 else "REAL_LAYOUT_PARTIAL" if npa == 1
                                        else "INSTRUMENT_BLIND")
    out["arm2"] = res2
    C.jdump(out, C.RES / "eval_162.json")
    log("eval written", res2["prereg"]["verdict"], res2.get("addendumA", {}).get("verdict"))


if __name__ == "__main__":
    {"controls": run_controls, "controls_addA": run_controls_addA, "eval": run_eval}[sys.argv[1]]()
