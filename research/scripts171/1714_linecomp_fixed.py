#!/usr/bin/env python3
"""Round 171 addendum: corrected line-composed controls. The `linecomp` in 1711 re-chunked the shuffled lines onto the
original skeleton, so most breaks still fell inside a source line (it is kept in controls_power171.json, flagged invalid).
Here whole poured lines keep their words and are permuted in order within each page, so in-line dependence is intact
and line-to-line dependence is destroyed. Latin/Italian have weak P, so this is reported as information; the gate is the planted step."""
import json, multiprocessing as mp, pathlib, random, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common171 as C
L = C.L
A_SIZE_INLINE = 8359


def linecomp2(tokens, seed):
    rng = random.Random(seed)
    pages = {}
    for t in tokens:
        pages.setdefault(t["pg"], {}).setdefault(t["ln"], []).append(t)
    out = []
    for pg, lines in pages.items():
        keys = list(lines)
        rng.shuffle(keys)
        for k in keys:
            out.extend(dict(t) for t in lines[k])
    return out


TOK = {}
def job(args):
    name, draw = args
    toks = TOK[name]
    inl, brk = C.text_junctions(toks)
    rng = random.Random(1000 + draw)
    pages = sorted({r["page"] for r in inl}); rng.shuffle(pages)
    cnt = {}
    for r in inl: cnt[r["page"]] = cnt.get(r["page"], 0) + 1
    keep, tot = set(), 0
    for p in pages:
        if tot >= A_SIZE_INLINE: break
        keep.add(p); tot += cnt[p]
    i2 = [r for r in inl if r["page"] in keep]; b2 = [r for r in brk if r["page"] in keep]
    o = C.analyse(i2, b2, C.Att(inl), seed=11 + draw, n_boot=100, R_obs=99, R_boot=10)
    return {"name": name, "inP": o["P_inline"]["excess"], "brkP": o["P_break"]["excess"], "stepP": o["step_P"], "rule": o["rule_step_P"], "ruleW": o["rule_step_W"], "stepW": o["step_W"]}


if __name__ == "__main__":
    TOK["latin_line_composed"] = linecomp2(L.load_corpus("latin_bede"), 171)
    TOK["dante_line_composed"] = linecomp2(L.load_corpus("italian_dante"), 171)
    voy = L.load_corpus("voynich_running", version="10b")
    TOK["voynich_line_composed_from_shuffled"] = linecomp2(L.shuffle_tokens(voy, "within_line", 5), 171)  # within-line shuffled, lines reordered: in-line order random
    jobs = [(n, d) for n in TOK for d in range(30)]
    res = mp.get_context("fork").Pool(6).map(job, jobs, chunksize=1)
    out = {}
    for n in TOK:
        r = [x for x in res if x["name"] == n]
        out[n] = {k: float(np.mean([x[k] for x in r])) for k in ("inP", "brkP", "stepP", "rule", "ruleW", "stepW")}
        out[n]["sd_stepP"] = float(np.std([x["stepP"] for x in r], ddof=1))
        print(n, {k: round(v, 4) for k, v in out[n].items()}, flush=True)
    json.dump(out, open(C.RES / "linecomp171.json", "w"), indent=2)
