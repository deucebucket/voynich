# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""v2.5 stroke-assembly study: score candidate configs on development data and synthetic tiles (no held-out data).

python3 -m tools.stroketrace.v2.study25 --images DIR --cache DIR --synth DIR --out OUT.json
        --configs NAME=JSON ... [--base v2.3.1] [--sets dev,tune,test25] [--cv] [--workers 8]

dev     data96/gt_A.json + gt_B.json (10 snippets, f66r traced by both: tracer A scored, as evalset does) plus
        Owner's two f54r regression cases (data96v2/regression.json, scored by evalset.regression_score)
tune    synthetic tune tiles (gendata split 'tune', seed 404)          -- for choosing parameters
test25  fresh synthetic tiles (gendata split 'test25', seed 2505)       -- for the final comparison only

Metrics are v1's (metrics.evaluate) pooled with eval_heldout.pooled; paired cluster bootstrap over snippets /
tiles (2000 resamples, seed 1) with eval_heldout.bootstrap. With --cv, A-vs-B cross-validation on dev: for every
candidate FAMILY (configs named FAMILY/...), the member with the best stroke F on one tracer team's snippets is
scored on the other team's snippets, and vice versa (pooled over both folds).
The frozen held-out set (data96v2/gt_heldout.json) is never read.
"""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from .. import metrics as M
from . import evalset as E, eval_heldout as EH, eval_synth as ES

ROOT = Path(__file__).resolve().parents[3]
DEV = [str(ROOT / "data96/gt_A.json"), str(ROOT / "data96/gt_B.json")]
REG = str(ROOT / "data96v2/regression.json")
COND = str(ROOT / "data96/conditions.json")


def dev_scores(images, cache, configs, log=lambda *a: None):
    r = E.run(DEV, images, cache, configs, conditions=COND, regression=REG, log=log)
    team = {}
    for gf in DEV:
        g = json.loads(Path(gf).read_text())
        for sn in g["snippets"]:
            team.setdefault(sn["id"], g.get("tracer", "?"))
    per = {n: {k: dict(v, team=team.get(k)) for k, v in r["per_snippet"][n].items() if "#" not in k} for n in configs}
    return per, r["regression"]


def _synth_job(args):
    key, img, meta, cache, configs = args
    need = set().union(*[E.needs(c) for c in configs.values()])
    probs = ES.tile_probs(cache, key, img, need)
    out = {}
    for name, cfg in configs.items():
        res = ES.run_trace(img, cfg, probs)
        gt = [np.asarray(s["pts"], float) for s in meta["strokes"]]
        out[name] = M.evaluate(gt, [s["dense"] for s in res["strokes"]], img.shape[:2], meta["junctions"], res["junctions"])
    return key, meta["condition"], out


def synth_scores(data, split, cache, configs, workers=8):
    tiles = ES.load_tiles(data, split)
    jobs = [(k, im, mt, cache, configs) for k, im, mt in tiles]
    per = {n: {} for n in configs}
    with Pool(workers) as p:
        for key, cond, out in p.imap_unordered(_synth_job, jobs, chunksize=4):
            for n, m in out.items():
                per[n][key] = dict(condition=cond, metrics=m)
    return per


def summarise(per, names, base, refs=()):
    pairs = [(n, base) for n in names if n != base] + [(n, r) for r in refs for n in names if n not in (r, base)]
    point, ci, diff = EH.bootstrap(per, names, pairs, ["all"])
    return dict(point=point["all"], ci=ci["all"], diff=diff["all"])


def eligible(p, ref, d_cl=0.02, d_st=0.03):
    """V2_5_SELECTION.md rule 1 (precision guard) on one pooled set."""
    return p["cl_precision"] >= ref["cl_precision"] - d_cl and p["stroke_precision"] >= ref["stroke_precision"] - d_st


def cv_dev(per, configs, ref="v2.3"):
    """A-vs-B cross-validation per family (configs named FAMILY/...): on one tracer team's snippets pick the member
    that passes the precision guard against `ref` with the highest centreline F (V2_5_SELECTION.md rules 1-2, dev
    part), score it on the other team's snippets; pooled over both folds."""
    fam = {}
    for n in configs:
        fam.setdefault(n.split("/")[0], []).append(n)
    teams = sorted({v["team"] for v in per[next(iter(configs))].values()})
    out = {}
    for f, members in fam.items():
        rows, picks = {}, {}
        for t in teams:
            tr = [k for k, v in per[members[0]].items() if v["team"] == t]
            te = [k for k, v in per[members[0]].items() if v["team"] != t]
            pr = {n: EH.pooled([per[n][k]["metrics"] for k in tr]) for n in members + [ref]}
            ok = [n for n in members if eligible(pr[n], pr[ref])] or [ref]
            best = max(ok, key=lambda n: pr[n]["cl_f"])
            picks[f"tuned_on_{t}"] = best
            for k in te:
                rows[k] = per[best][k]
        out[f] = dict(picks=picks, rows=rows, pooled=EH.pooled([v["metrics"] for v in rows.values()]))
    return out


def grid():
    """The V2_5_SELECTION.md candidate grid (family v25)."""
    base = dict(prob="mix", graph="v21", paint=True, centre=True, hair=True, end_extend=True)
    out = {}
    for e in (0.6, 1.0, 1.5):
        for c in (0.3, 0.4, 0.5):
            for lw, lp in [(None, None)] + [(w, p) for w in (0.5, 1.0) for p in (0.5, 0.7)]:
                prm = dict(edge_gap_px=0, end_ext_w=e, centre_t=c)
                cfg = dict(base, prm=prm)
                if lw is not None:
                    cfg["leg_prune"] = True
                    prm.update(leg_w=lw, leg_p=lp)
                out[f"v25/e{e}_c{c}_l{lw if lw is not None else 'off'}_p{lp if lp is not None else '-'}"] = cfg
    return out


def select(res, ref="v2.3", family="v25/"):
    """V2_5_SELECTION.md rules 1-4 applied to a study25 result with sets dev + tune. Returns (pick, table)."""
    table = {}
    for n in res["configs"]:
        if not n.startswith(family):
            continue
        d, t = res["dev"]["point"][n], res["tune"]["point"][n]
        reg = res["regression"][n]
        reg_ok = all(v["cover"] >= 0.8 for r in reg.values() for v in r.values())
        ok = eligible(d, res["dev"]["point"][ref]) and eligible(t, res["tune"]["point"][ref]) and reg_ok
        c = res["configs"][n]
        table[n] = dict(eligible=bool(ok), regression_ok=reg_ok, score=(d["cl_f"] + t["cl_f"]) / 2,
                        stroke_f=(d["stroke_f"] + t["stroke_f"]) / 2,
                        simplicity=(0 if not c.get("leg_prune") else 1, abs(c["prm"]["centre_t"] - 0.5), abs(c["prm"]["end_ext_w"] - 1.0)),
                        dev_cl_precision=d["cl_precision"], tune_cl_precision=t["cl_precision"],
                        dev_stroke_precision=d["stroke_precision"], tune_stroke_precision=t["stroke_precision"])
    ok = {n: v for n, v in table.items() if v["eligible"]}
    if not ok:
        return None, table
    best = max(v["score"] for v in ok.values())
    tied = [n for n, v in ok.items() if v["score"] >= best - 0.002]
    tied.sort(key=lambda n: (-round(ok[n]["stroke_f"], 6), ok[n]["simplicity"]))
    return tied[0], table


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True); ap.add_argument("--cache", required=True)
    ap.add_argument("--synth"); ap.add_argument("--out", required=True)
    ap.add_argument("--configs", nargs="+", required=True); ap.add_argument("--base", default="v2.3.1")
    ap.add_argument("--also-ref", nargs="*", default=[], help="extra reference configs for paired differences")
    ap.add_argument("--sets", default="dev,tune"); ap.add_argument("--cv", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--select", help="apply V2_5_SELECTION.md to this study25 result (dev + tune) and exit")
    if argv is None:
        import sys
        argv = sys.argv[1:]
    if "--select" in argv:
        fn = argv[argv.index("--select") + 1]
        r = json.loads(Path(fn).read_text())
        pick, table = select(r)
        for n, v in sorted(table.items(), key=lambda kv: -kv[1]["score"]):
            print(f"{n:30s} eligible {v['eligible']!s:5s} score {v['score']:.4f} strokeF {v['stroke_f']:.4f} "
                  f"devP {v['dev_cl_precision']:.3f} tuneP {v['tune_cl_precision']:.3f} devSP {v['dev_stroke_precision']:.3f} "
                  f"tuneSP {v['tune_stroke_precision']:.3f}")
        print("PICK", pick)
        Path(fn).with_name(Path(fn).stem + "_selection.json").write_text(json.dumps(dict(pick=pick, table=table), indent=1, default=float))
        return
    a = ap.parse_args(argv)
    lad = json.loads((ROOT / "docs/stroketrace/v2_ladder.json").read_text())["configs"]
    configs = {}
    for c in a.configs:
        if c == "GRID":
            configs.update(grid())
            continue
        n, j = c.split("=", 1) if "=" in c else (c, None)
        configs[n] = json.loads(j) if j else lad[n]
    names = list(configs)
    res = dict(configs=configs, base=a.base)
    for s in a.sets.split(","):
        if s == "dev":
            per, reg = dev_scores(a.images, a.cache, configs)
            res["dev"] = summarise(per, names, a.base, a.also_ref)
            res["dev"]["per_snippet"] = {n: {k: v["metrics"] for k, v in per[n].items()} for n in names}
            res["regression"] = reg
            if a.cv:
                cv = cv_dev(per, {n: c for n, c in configs.items() if "/" in n})
                res["dev_cv"] = {f: dict(picks=v["picks"], pooled=v["pooled"]) for f, v in cv.items()}
        else:
            per = synth_scores(a.synth, s, str(Path(a.cache) / "synth"), configs, a.workers)
            res[s] = summarise(per, names, a.base, a.also_ref)
            res[s]["per_tile"] = {n: {k: v["metrics"] for k, v in per[n].items()} for n in names}
        print("==", s, flush=True)
        if s in res:
            for n in names:
                p = res[s]["point"][n]
                d = res[s]["diff"].get(f"{n} - {a.base}", {})
                print(f"{n:34s} clF {p['cl_f']:.3f} P {p['cl_precision']:.3f} R {p['cl_recall']:.3f} | sF {p['stroke_f']:.3f} "
                      f"sP {p['stroke_precision']:.3f} sR {p['stroke_recall']:.3f} | jF {p['junction_f']:.3f}"
                      + (f" | dR {d['cl_recall']['point']:+.3f} dP {d['cl_precision']['point']:+.3f} dsF {d['stroke_f']['point']:+.3f}"
                         if d else ""), flush=True)
    if "regression" in res:
        for n in names:
            print(n, {k: {t: (v["cover"], v["closed_loop_traced"]) for t, v in r.items()} for k, r in res["regression"][n].items()})
    if "dev_cv" in res:
        for f, v in res["dev_cv"].items():
            p = v["pooled"]
            print("CV", f, v["picks"], f"clF {p['cl_f']:.3f} P {p['cl_precision']:.3f} R {p['cl_recall']:.3f} sF {p['stroke_f']:.3f} "
                  f"sP {p['stroke_precision']:.3f} jF {p['junction_f']:.3f}")
    Path(a.out).write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
