#!/usr/bin/env python3
"""Round 77 controls (prereg scripts77/PREREG77_SECTION_SCALING.md, section Controls).
1 Culpeper simples vs compounds (genre-like)   2 planted line-grammar hybrid (parameter-like)
3 within-source halves (none)                  4 pure generator run, native section tables (information)
Out: results77/controls_*.json"""
import sys, json, time, pathlib, collections
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common77 as C
import analysis77 as A

TIERS = (1000, 2000, 5000)
R = 1000


def culpeper_units():
    d = json.load(open(C.BASE / "data62" / "culpeper_tokens.json"))
    units = []
    for p in d["pages"]:
        toks = [{"w": w, "u": list(w), "pg": p["pg"], "li": False, "lf": False, "pi": False} for w, _ in p["words"]]
        units.append({"id": p["pg"], "toks": toks, "cell": p["se"]})
    return units


def halves(units, cells, tag):
    """first / second half (by bifolium or page order) of each listed cell, tokens split at the half."""
    out = {}
    for c in cells:
        us = [u for u in units if u["cell"] == c]
        tot = sum(len(u["toks"]) for u in us)
        acc, first, second = 0, [], []
        for u in us:
            (first if acc < tot / 2 else second).append(u)
            acc += len(u["toks"])
        out[f"{tag}:{c}"] = [dict(u, cell="h1") for u in first] + [dict(u, cell="h2") for u in second]
    return out


def sim_units(rules, seed, plant_cell=None, rules_b=None, seed_b=None):
    sys.path.insert(0, str(C.BASE / "scripts53"))
    import sim53
    fit = sim53.load_fit()
    par = sim53.params_for("gscL", fit)
    A_ = sim53.generate(seed, "gscL", rules, fit["tables"], par)
    if plant_cell is None:
        toks = A_
    else:
        B_ = sim53.generate(seed_b, "gscL", rules_b, fit["tables"], par)
        pages_b = {t["pg"] for t in C_vyn_units_cell_pages(plant_cell)}
        toks = [b if b["pg"] in pages_b else a for a, b in zip(A_, B_)]
    # bifolium units with the Voynich labels (the skeleton is the Voynich one)
    vu = C.voynich_units()
    pg2u = {}
    for u in vu:
        for t in u["toks"]:
            pg2u[t["pg"]] = u["id"]
    lab = {u["id"]: u["cell"] for u in vu}
    d = collections.OrderedDict()
    for t in toks:
        d.setdefault(pg2u[t["pg"]], []).append(t)
    return [{"id": k, "toks": v, "cell": lab[k]} for k, v in d.items()]


def C_vyn_units_cell_pages(cell):
    out = []
    for u in C.voynich_units():
        if u["cell"] == cell:
            out += [{"pg": t["pg"]} for t in u["toks"]]
    return out


def job(args):
    name, N, kind = args
    if kind == "culp":
        units = culpeper_units()
        res = A.analyze(units, N, pairs=[("compounds", "simples")], lines=False, b=2, R=R, seed=7702)
    elif kind == "culp_half":
        us = [u for u in culpeper_units() if u["cell"] == "compounds"]
        units = halves(culpeper_units(), ["compounds"], "culp")["culp:compounds"]
        res = A.analyze(units, N, pairs=[("h1", "h2")], lines=False, b=2, R=R, seed=7703, min_factor=1.1)
    elif kind == "plant":
        units = sim_units("J TW LS ALT LE", 7701, plant_cell="stars_B", rules_b="J TW ALT", seed_b=7702)
        res = A.analyze(units, N, pairs=[("stars_B", "herbal_A"), ("biological_B", "herbal_A"), ("biological_B", "stars_B")],
                        b=2, R=R, seed=7704)
    elif kind == "pure":
        units = sim_units("J TW LS ALT LE", 7701)
        res = A.analyze(units, N, pairs=[("stars_B", "herbal_A"), ("biological_B", "herbal_A"), ("biological_B", "stars_B")],
                        b=2, R=R, seed=7705)
    elif kind.startswith("vhalf:"):
        cell = kind.split(":")[1]
        vu = C.voynich_units()
        units = halves(vu, [cell], "v")["v:" + cell]
        res = A.analyze(units, N, pairs=[("h1", "h2")], b=2, R=R, seed=7706, min_factor=1.1)
    elif kind == "purehalf":
        units = sim_units("J TW LS ALT LE", 7701)
        units = halves(units, ["herbal_A"], "s")["s:herbal_A"]
        res = A.analyze(units, N, pairs=[("h1", "h2")], b=2, R=R, seed=7707, min_factor=1.1)
    res["kind"] = kind
    out = C.RES / f"controls_{name}_N{N}.json"
    out.write_text(json.dumps(res, indent=1))
    return str(out), {k: (v["class"], v["sig"], v["sig_restricted"]) for k, v in res["pairs"].items()}, res["cells"]


if __name__ == "__main__":
    only = sys.argv[1:] 
    jobs = []
    for N in TIERS:
        jobs += [("culp", N, "culp"), ("plant", N, "plant"), ("pure", N, "pure")]
    for N in (1000, 2000):
        jobs += [("culphalf", N, "culp_half"), ("purehalf", N, "purehalf")]
        for c in ("herbal_A", "biological_B", "stars_B"):
            jobs.append((f"vhalf_{c}", N, f"vhalf:{c}"))
    if only:
        jobs = [j for j in jobs if j[0] in only]
    with Pool(2) as p:
        for o, cl, cells in p.imap_unordered(job, jobs):
            print(o, cells, cl, flush=True)
