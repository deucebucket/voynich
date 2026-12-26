#!/usr/bin/env python3
"""Round 80 run (prereg scripts80/PREREG80_LINE_LAG.md, issue #324).

Every text: page position-stratified null (primary), bifolium position-stratified (secondary),
page unstratified (tertiary), 200 seeds each.  Power blocks of >= 400 lines (whole pages).
Voynich: full corpus and six section x Currier cells.
Deviation D1 (report): two extra generators with the grille pointer re-drawn at every line start
(LG_grille_rp, LG_gscL_rp), i.e. truly line-independent table generators; added after G2 showed that
the round-53 grille pointer walks through the 40-row table across lines.
-> results80/controls.json, results80/voynich.json, results80/blocks.json
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, inspect, pathlib, collections, time
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common80 as C

CELLS = [("herbal", "A"), ("stars", "B"), ("biological", "B"), ("herbal", "B"), ("pharmaceutical", "A"),
         ("text_only", "B")]
BLOCK_TEXTS = ["tang", "kieu", "dante", "hymns", "bede", "LG_grille_s0", "LG_grille_rp_s0", "plant2_voynich",
               "litany", "accounts", "LG_gsc3_s0", "timm"]


def make_rp(name, seed):
    """D1: round-53 generator with the grille pointer re-drawn at the start of every line."""
    import sim53
    if not hasattr(sim53, "generate_rp"):
        src = inspect.getsource(sim53.generate).replace("def generate(", "def generate_rp(")
        anchor = '        src = [w for ln in page_lines[-3:] for w in ln] if base == "gsc3" else None\n'
        assert anchor in src
        src = src.replace(anchor, anchor + "        for _k in list(ptr):\n            ptr[_k] = rng.randrange(R_GRILLE)\n")
        exec(compile(src, "sim53_rp", "exec"), sim53.__dict__)
    fit = sim53.load_fit()
    _, base, rules, pbase = sim53.SETTINGS[sim53.INDEX[name]]
    return sim53.generate_rp(sim53.gen_seed(name, seed) + 7, base, rules, fit["tables"], sim53.params_for(pbase, fit))


def all_texts():
    T = C.build_all()
    vb = C.voynich_bifolia()
    for name in ("LG_grille", "LG_gscL"):
        T[f"{name}_rp_s0"] = ("generator_rp", C.add_bifolia(C.lines_from_tokens(make_rp(name, 0)), vb))
    return T


def cell_of_lines(lines):
    first = {}
    for l in lines:
        first.setdefault((l["pg"], l["par"]), (l["se"], l["cu"]))
    return [first[(l["pg"], l["par"])] for l in lines]


def job(arg):
    tag, lines = arg
    t0 = time.time()
    out = {"page": C.analyze(lines, "pg", True),
           "bif": C.analyze(lines, "bif", True),
           "page_unstrat": C.analyze(lines, "pg", False)}
    print(tag, out["page"]["class"], out["bif"]["class"], round(time.time() - t0, 1), flush=True)
    return tag, out


def block_job(arg):
    name, bi, lines = arg
    r = C.analyze(lines, "pg", True)
    return name, bi, {"n_lines": len(lines), "class": r["class"], "periodic_pass": r["periodic_pass"],
                      "adjacent_pass": r["adjacent_pass"]}


def main():
    T = all_texts()
    ctrl_jobs = [(n, ls) for n, (g, ls) in T.items() if n != "voynich"]
    voy = T["voynich"][1]
    cells = cell_of_lines(voy)
    v_jobs = [("voynich:full", voy)]
    for se, cu in CELLS:
        v_jobs.append((f"voynich:{se}_{cu}", [l for l, c in zip(voy, cells) if c == (se, cu)]))
    blk = []
    for n in BLOCK_TEXTS:
        for bi, b in enumerate(C.page_blocks(T[n][1])):
            blk.append((n, bi, b))
    with Pool(3) as pool:
        ctrl = dict(pool.imap_unordered(job, ctrl_jobs))
        C.jdump({n: dict(group=T[n][0], **ctrl[n]) for n in T if n in ctrl}, C.RES / "controls.json")
        blocks = collections.defaultdict(list)
        for n, bi, r in pool.imap_unordered(block_job, blk):
            blocks[n].append(dict(block=bi, **r))
        for n in blocks:
            blocks[n].sort(key=lambda d: d["block"])
        C.jdump(blocks, C.RES / "blocks.json")
        vres = dict(pool.imap_unordered(job, v_jobs))
        C.jdump({k: vres[k] for k, _ in v_jobs}, C.RES / "voynich.json")


if __name__ == "__main__":
    main()
