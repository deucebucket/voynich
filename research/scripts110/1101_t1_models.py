#!/usr/bin/env python3
"""Round 110 T1 simulated scribes and controls (prereg scripts110/PREREG110_FOLLOWUPS.md, T1; #437).

Currier B only, re-carved; directions d1 (FIT H1, EVAL H2; primary) and d2 (FIT H2, EVAL H1); prefix sets PFX4, PFX6.
Per direction and set: calibration on the FIT half; SPELL, SET, WRAP, SPELL+WRAP, SET+WRAP x (30 calibration + 30
validation seeds) on the EVAL half; SPELL10, shuffled, ADD (30 each). Each simulated corpus has its own 30-replicate
null (round 98 code). Then Timm (EVAL-half pages) and the size-matched natural-text gate. No Voynich measure here.
Checkpoints: results110/work/t1_jobs.jsonl (one line per job; resumable). -> results110/t1_models.json
"""
import sys, json, time, pathlib, importlib.util, collections
import multiprocessing as mp

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("t1lib", HERE / "1100_t1_lib.py")
T = importlib.util.module_from_spec(_spec)
sys.modules["t1lib"] = T
_spec.loader.exec_module(T)
L = T.L
WORK = T.RES / "work"
WORK.mkdir(exist_ok=True)
CK = WORK / "t1_jobs.jsonl"
DOFF = {"d1": 0, "d2": 50000}
G = {}


def setup():
    tk = T.b_tokens()
    sp = T.split(tk)
    for d, (fh, eh) in T.DIRS.items():
        cf, _ = L.corp_pages(tk, sp["pages"][fh])
        ce, tke = L.corp_pages(tk, sp["pages"][eh])
        G[d] = {"ce": ce, "meta": L.L.line_meta(ce, tke), "cf": cf, "eval_pages": sp["pages"][eh]}
        for ps, (pfx, _) in L.PSETS.items():
            G[(d, ps)] = L.calibrate(cf, None, pfx)
    return tk, sp


def job(args):
    kind, seed, d, ps = args
    pfx = L.PSETS[ps][0]
    g = G[d]
    s = L.shuffle(g["ce"], seed) if kind == "shuffled" else L.build(kind, g["ce"], g["meta"], G[(d, ps)], seed)
    b = L.brief(L.score(s, pfx, None, L.N_NULL, 1_000_000 + seed * 100))
    b.update(kind=kind, seed=seed, dir=d, ps=ps)
    return b


def all_jobs():
    jobs = []
    for d in T.DIRS:
        o = DOFF[d]
        for ps in L.PSETS:
            for k, kind in enumerate(L.MODELS):
                for j in range(L.N_SEEDS):
                    jobs += [(kind, 110200 + 100 * k + j + o, d, ps), (kind, 110700 + 100 * k + j + o, d, ps)]
            for j in range(L.N_SEEDS):
                jobs += [("SPELL10", 111200 + j + o, d, ps), ("shuffled", 110600 + j + o, d, ps), ("ADD", 110630 + j + o, d, ps)]
    return jobs


def key(kind, seed, d, ps):
    return f"{kind}|{seed}|{d}|{ps}"


def main():
    t0 = time.time()
    tk, sp = setup()
    for d in T.DIRS:
        for ps in L.PSETS:
            c = G[(d, ps)]
            print(d, ps, "N_fit", c["N_fit"], "R_prereg %.3f q %.3f |map| %d res %s" % (
                c["R_prereg"], c["set_q"], len(c["spell_any"]["map"]),
                {u: round(x, 3) for u, x in c["spell_any"]["res"].items()}), flush=True)
    done = {}
    if CK.exists():
        for line in open(CK):
            r = json.loads(line)
            done[key(r["kind"], r["seed"], r["dir"], r["ps"])] = r
    jobs = [j for j in all_jobs() if key(*j) not in done]
    print("jobs total", len(all_jobs()), "to do", len(jobs), flush=True)
    with mp.get_context("fork").Pool(L.NPROC) as pool, open(CK, "a") as fh:
        for i, r in enumerate(pool.imap_unordered(job, jobs, chunksize=1)):
            fh.write(json.dumps(r, default=float) + "\n")
            fh.flush()
            done[key(r["kind"], r["seed"], r["dir"], r["ps"])] = r
            if (i + 1) % 20 == 0:
                print("t1 jobs", i + 1, "/", len(jobs), "%.0fs" % (time.time() - t0), flush=True)
    # sims grouped as round 98: <kind>|cal|eval, <kind>|val|eval, <kind>|ctl|eval, per direction and set
    out = {"split": {"n_pages": {h: len(v) for h, v in sp["pages"].items()}}, "calibration": {}, "sims": {}, "single": {}}
    for d in T.DIRS:
        for ps in L.PSETS:
            c = G[(d, ps)]
            out["calibration"][f"{d}|{ps}"] = {"N_fit": c["N_fit"], "R_prereg": c["R_prereg"], "set_q": c["set_q"],
                                               "set_size": len(c["set_V"]), "r_u": c["r_u"],
                                               "spell_any_map_n": len(c["spell_any"]["map"]), "spell_any_res": c["spell_any"]["res"]}
            sims = collections.defaultdict(list)
            for r in done.values():
                if r["dir"] != d or r["ps"] != ps:
                    continue
                base = r["seed"] - DOFF[d]
                if r["kind"] in L.MODELS:
                    part = "cal" if base < 110700 else "val"
                    sims[f"{r['kind']}|{part}|eval"].append(r)
                else:
                    sims[f"{r['kind']}|ctl|eval"].append(r)
            for v in sims.values():
                v.sort(key=lambda r: r["seed"])
            out["sims"][f"{d}|{ps}"] = dict(sims)
    # Timm on EVAL-half pages, and the size-matched natural gate
    sck = WORK / "t1_single.json"
    single = json.load(open(sck)) if sck.exists() else {}
    with mp.get_context("fork").Pool(L.NPROC) as pool:
        ttk = L.recarve_tokens(L.K51.control("timm"))
        for d in T.DIRS:
            nev = sum(1 for _ in L.eligible(G[d]["ce"]))
            for ps, (pfx, pfx_p) in L.PSETS.items():
                kt = f"timm|{d}|{ps}"
                if kt not in single:
                    tc, _ = L.corp_pages(ttk, G[d]["eval_pages"])
                    single[kt] = L.brief(L.score(tc, pfx, None, L.N_NULL, 2_110_000 + DOFF[d], pool, detail=True))
                    json.dump(single, open(sck, "w"), default=float)
                for k, name in enumerate(["herbarium_de", "pittura_it", "pliny_la"]):
                    kn = f"nat|{d}|{ps}|{name}"
                    if kn in single:
                        continue
                    c = L.M.Corp(L.K51.control(name))
                    lf = L.line_filter(c, L.L.first_pages_with(c, nev))
                    r = L.score(c, pfx_p, lf, L.N_NULL, 3_110_000 + 1000 * k + DOFF[d], pool, lm=True, detail=True)
                    s, o = r["summary"], r["obs"]
                    single[kn] = {"N": o["N"], "N_target": nev, "phi_ex": s["phi_ex"], "phi_null_sd": s["phi"]["null_sd"],
                                  "R_prereg": o["R_prereg"], "measures": r["measures"]}
                    json.dump(single, open(sck, "w"), default=float)
                    print(kn, o["N"], "phi_ex %.4f sd %.4f" % (s["phi_ex"], s["phi"]["null_sd"]), "%.0fs" % (time.time() - t0), flush=True)
                names = ["herbarium_de", "pittura_it", "pliny_la"]
                single[f"g_nat_size|{d}|{ps}"] = max(single[f"nat|{d}|{ps}|{n}"]["phi_ex"] + 2 * single[f"nat|{d}|{ps}|{n}"]["phi_null_sd"]
                                                     for n in names)
    out["single"] = single
    out["seconds"] = time.time() - t0
    L.jdump(out, T.RES / "t1_models.json")
    for dk, sims in out["sims"].items():
        for k2 in sorted(sims):
            rows = sims[k2]
            med = {m: sorted(r["measures"][m] for r in rows)[len(rows) // 2] for m in ("M1", "M2", "M3", "M4", "M5")}
            print(dk, k2, len(rows), {m: round(x, 3) for m, x in med.items()})
    print("done %.0fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
