"""The preregistered held-out scoring run (docs/stroketrace/V2_PLAN.md sections 3-4). Run ONCE on frozen code.

python3 -m tools.stroketrace.v2.eval_heldout --gt data96v2/gt_heldout.json --images DIR --cache DIR --out results96v2/heldout

Configs (the ablation ladder, frozen in LADDER below) are scored with v1's metrics; the paired cluster
bootstrap (2000 resamples of snippets, seed 1) gives 95 % percentile CIs per condition for each metric and
for each difference (rung vs the rung below, and every rung vs v1). Decision rules are applied exactly as
written in the plan and the verdicts are written next to the numbers. The git commit of the code is recorded.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

from .. import metrics as M
from . import evalset as E, direction as D

LADDER = {}            # filled by freeze_ladder() from docs/stroketrace/v2_ladder.json (committed before the run)
METRICS = ("cl_f", "cl_precision", "cl_recall", "stroke_f", "junction_f", "stroke_recall", "stroke_precision",
           "junction_recall", "junction_precision", "mean_dist")


def pooled(rows):
    p = M.pool(rows)
    sr, sp = p.get("stroke_recall", 0), p.get("stroke_precision", 0)
    jr, jp = p.get("junction_recall", float("nan")), p.get("junction_precision", float("nan"))
    p["stroke_f"] = 2 * sr * sp / (sr + sp) if sr + sp > 0 else 0.0
    p["junction_f"] = 2 * jr * jp / (jr + jp) if (jr + jp) > 0 else 0.0
    return p


def bootstrap(per, configs, ref_pairs, conds, B=2000, seed=1):
    """per[name][sid] = metrics dict. Returns {cond: {name: {metric: [lo, hi]}}, diffs: {cond: {pair: {metric: [lo, hi]}}}}"""
    rng = np.random.default_rng(seed)
    out_ci, out_diff, point = {}, {}, {}
    for c in conds:
        sids = sorted(k for k, v in per[configs[0]].items() if c == "all" or v["condition"] == c)
        if not sids:
            continue
        point[c] = {n: pooled([per[n][s]["metrics"] for s in sids]) for n in configs}
        draws = {n: {m: [] for m in METRICS} for n in configs}
        for _ in range(B):
            pick = rng.choice(sids, len(sids), replace=True)
            for n in configs:
                p = pooled([per[n][s]["metrics"] for s in pick])
                for m in METRICS:
                    draws[n][m].append(p.get(m, float("nan")))
        out_ci[c] = {n: {m: [float(np.nanpercentile(draws[n][m], 2.5)), float(np.nanpercentile(draws[n][m], 97.5))]
                         for m in METRICS} for n in configs}
        out_diff[c] = {}
        for a, b in ref_pairs:
            out_diff[c][f"{a} - {b}"] = {m: dict(point=point[c][a].get(m, np.nan) - point[c][b].get(m, np.nan),
                                                 ci=[float(np.nanpercentile(np.subtract(draws[a][m], draws[b][m]), 2.5)),
                                                     float(np.nanpercentile(np.subtract(draws[a][m], draws[b][m]), 97.5))])
                                         for m in METRICS}
    return point, out_ci, out_diff


def decide(point, diff, ladder_order, targets):
    """Apply V2_PLAN.md decision rules. targets: {rung: (metric, condition)}."""
    verdict = {}
    for i in range(1, len(ladder_order)):
        r, below = ladder_order[i], ladder_order[i - 1]
        if r not in targets:
            continue
        dall = diff["all"][f"{r} - {below}"]["cl_f"]
        b_ok = dall["ci"][0] > -0.01
        tres = []
        for m, c in targets[r]:
            d = diff.get(c, {}).get(f"{r} - {below}", {}).get(m)
            tres.append(dict(target=f"{m} ({c})", diff=d, passed=bool(d is not None and d["ci"][0] > 0)))
        a_ok = any(t["passed"] for t in tres)               # a rung with two named targets ships if either passes
        verdict[r] = dict(ships=bool(a_ok and b_ok), targets=tres, overall_cl_f_diff=dall,
                          reason=("a target CI excludes 0" if a_ok else "no target CI excludes 0") + "; " +
                                 ("overall F not worse (CI lower > -0.01)" if b_ok else "overall F may drop (CI lower <= -0.01)"))
    return verdict


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True); ap.add_argument("--images", required=True)
    ap.add_argument("--cache", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--ladder", default=str(Path(__file__).resolve().parents[3] / "docs/stroketrace/v2_ladder.json"))
    a = ap.parse_args(argv)
    lad = json.loads(Path(a.ladder).read_text())
    configs = lad["configs"]; order = lad["order"]; final = lad["final"]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                            cwd=Path(__file__).resolve().parents[3]).stdout.strip()
    dir_rows = {n: [] for n in configs}
    gt = json.loads(Path(a.gt).read_text())
    labels = {s["id"]: s.get("direction_labels", []) for s in gt["snippets"]}

    def hook(name, sid, sn, crop, off, res):
        lab = labels.get(sid) or []
        if not lab:
            return
        if name != "v1":
            D.annotate(res["strokes"], crop)
        for L in lab:
            G = M.resample_xy(np.asarray(L["pts"], float) - off)
            for s in res["strokes"]:
                Dd = np.asarray(s["dense"])
                if len(Dd) < 6:
                    continue
                d1 = np.min(np.hypot(Dd[:, None, 0] - G[None, :, 0], Dd[:, None, 1] - G[None, :, 1]), 1)
                if (d1 <= 3).mean() < 0.6:
                    continue
                fwd = np.hypot(*(Dd[0] - G[0])) + np.hypot(*(Dd[-1] - G[-1])) < np.hypot(*(Dd[0] - G[-1])) + np.hypot(*(Dd[-1] - G[0]))
                dr = s.get("direction")
                dir_rows[name].append(dict(snippet=sid, call=dr, correct=None if dr not in ("forward", "backward") else
                                           ((dr == "forward") == bool(fwd))))
                break
    r = E.run([a.gt], a.images, a.cache, configs, log=print, hook=hook)
    per = {n: {k: v for k, v in r["per_snippet"][n].items() if "#" not in k} for n in configs}
    conds = ["clean", "faded", "paint", "drawings", "all"]
    pairs = [(order[i], order[i - 1]) for i in range(1, len(order))] + [(n, "v1") for n in order if n != "v1"]
    pairs = list(dict.fromkeys(pairs))
    point, ci, diff = bootstrap(per, list(configs), pairs, conds)
    targets = {k: [tuple(x) for x in v] for k, v in lad["targets"].items()}
    verdict = decide(point, diff, order, targets)
    dall = diff["all"][f"{final} - v1"]
    switch = dict(
        cl_f_ci_lower_gt_minus001=dall["cl_f"]["ci"][0] > -0.01,
        stroke_or_junction_f_up=(dall["stroke_f"]["ci"][0] > 0) or (dall["junction_f"]["ci"][0] > 0),
        no_condition_drop_gt_003=all((point[c][final]["cl_f"] - point[c]["v1"]["cl_f"]) >= -0.03 for c in conds if c in point))
    switch["switch_dashboard"] = all(switch.values())
    claims = {"1 centreline F (all)": dall["cl_f"], "2 paint precision": diff.get("paint", {}).get(f"{final} - v1", {}).get("cl_precision"),
              "3 stroke F (all)": dall["stroke_f"], "4 junction F (all)": dall["junction_f"]}
    claims = {k: dict(v, passed=bool(v and v["ci"][0] > 0)) if v else None for k, v in claims.items()}
    dsum = {}
    for n, rows in dir_rows.items():
        dec = [x for x in rows if x["correct"] is not None]
        k = sum(x["correct"] for x in dec)
        from .eval_synth import wilson
        dsum[n] = dict(labelled_strokes_matched=len(rows), called=len(dec), correct=k, wilson95=wilson(k, len(dec)),
                       established=bool(len(dec) >= 20 and wilson(k, len(dec))[0] > 0.5))
    res = dict(commit=commit, ladder=lad, n_snippets=len(per[final]), point=point, ci=ci, diff=diff, ship_verdicts=verdict,
               dashboard_switch=switch, primary_claims=claims, direction_real=dsum, per_snippet=r["per_snippet"])
    (out / "heldout_eval.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(dict(verdict=verdict, switch=switch, claims=claims, direction=dsum), indent=1, default=float))


if __name__ == "__main__":
    main()
