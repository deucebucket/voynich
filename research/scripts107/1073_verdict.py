#!/usr/bin/env python3
"""Round 107 step 3: criteria, sanity gate, positive control, control gates, the original verdict rule and
Gemini's win rules (addendum A), effective parameters, chunk contribution, tables and figure.
results107/voynich_ref.json + tune_*.jsonl + eval_runs.jsonl -> results107/verdict.json, tables.md, pareto.png"""
import sys, json, math, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib107 as X
import numpy as np

EVAL_SEEDS = list(range(107100, 107130))
HELD = set(range(107200, 107210))
M, CON = X.METRICS, X.CONSTRAINTS
NC = len(CON)
FAMS = ["R1", "R2", "R2cf", "R3"]
PC_FAMS = FAMS + ["N1"]


def val(m, k):
    v = m.get(k)
    return float(v) if isinstance(v, (int, float)) and v is not None else float("nan")


def seed_D(r, tgt, sd):
    return X.dist(X.zvec(r, tgt, sd))


def summarise(rows, tgt, sd, nboot=2000, seed=107900):
    mean = X.mean_vec(rows)
    z = X.zvec(mean, tgt, sd)
    met = X.constraints_met(z)
    out = {"n": len(rows), "mean": mean,
           "sd_seed": {k: (float(np.nanstd([val(r, k) for r in rows], ddof=1)) if len(rows) > 1 else None) for k in M},
           "z": z, "fits": {k: X.fits(z, k) for k in M}, "met": met, "n_met": int(sum(met.values())),
           "n_fit": int(sum(X.fits(z, k) for k in M)),
           "seed_fit_share": {k: float(np.mean([X.fits(X.zvec(r, tgt, sd), k) for r in rows])) for k in M},
           "D": X.dist(z), "nwce_reported": float(np.nanmean([val(r, "nwce") for r in rows]))}
    if len(rows) > 1:
        rng = np.random.default_rng(seed)
        bs = [X.dist(X.zvec(X.mean_vec([rows[i] for i in rng.integers(0, len(rows), len(rows))]), tgt, sd))
              for _ in range(nboot)]
        out["D_ci95_seed"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
    # Gemini viability gate
    core = [k for c in X.CORE for k in CON[c]]
    flips = [k for k in ("later_rarer", "dir82") if mean[k] == mean[k] and mean[k] > 0.55]
    if mean["rho_wrap"] == mean["rho_wrap"] and mean["rho_wrap"] > 0.15:
        flips.append("rho_wrap")
    out["viable"] = all(z[k] == z[k] and abs(z[k]) <= 3 for k in core) and not flips
    out["viable_misses"] = [k for k in core if not (z[k] == z[k] and abs(z[k]) <= 3)]
    out["flips"] = flips
    return out


def nearest(x, cents, sd):
    best = None
    for fam, c in cents.items():
        d = [min(abs(val(x, k) - c[k]) / sd[k], X.ZCAP) ** 2 for k in M
             if val(x, k) == val(x, k) and c[k] == c[k] and sd[k]]
        dd = math.sqrt(sum(d) / len(d)) if d else float("inf")
        if best is None or dd < best[0]:
            best = (dd, fam)
    return best[1]


def f(x, n=3):
    if x is None or (isinstance(x, float) and x != x):
        return "nan"
    return f"{x:.{n}f}" if isinstance(x, float) else str(x)


def main():
    ref = X.ref()
    tgt, sd = ref["eval"], ref["sd_half"]
    tol = {k: max(2 * sd[k], abs(ref["fit"][k] - tgt[k])) for k in M}
    runs = collections.defaultdict(list)
    for l in open(X.RES / "eval_runs.jsonl"):
        d = json.loads(l)
        runs[d["name"]].append(d)
    tuned = {}
    for fam in FAMS:
        rows = [json.loads(l) for l in open(X.RES / f"tune_{fam}.jsonl")]
        b = min(rows, key=lambda r: r["obj"])
        alt = min((r for r in rows if r["par"]["e1"] != b["par"]["e1"]), key=lambda r: r["obj"])
        ep = X.effective_params(fam)
        tuned[fam] = {"par": b["par"], "obj_fit": b["obj"], "k": b["k"], "n_candidates": len(rows),
                      "alt_par": alt["par"], "alt_obj_fit": alt["obj"], "eff_params": ep,
                      "eff_total": ep["total_" + b["par"]["e1"]]}
    S = {}
    for name, rs in runs.items():
        if name.startswith("boot_"):
            continue
        rows = [r["m"] for r in sorted(rs, key=lambda r: r["seed"]) if r["seed"] not in HELD]
        S[name] = summarise(rows, tgt, sd)
    S["voynich_FIT"] = summarise([ref["fit"]], tgt, sd)
    sanity = S["voynich_FIT"]["n_met"] >= NC - 1
    # page bootstrap of D
    boot = {}
    for fam in FAMS:
        ds = [seed_D(r["m"], tgt, sd) for r in runs.get(f"boot_{fam}", [])]
        if ds:
            boot[fam] = {"n": len(ds), "ci95": [float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))],
                         "median": float(np.median(ds))}
    # positive control
    cents = {fam: S[fam]["mean"] for fam in PC_FAMS}
    pc_rows, per = [], collections.Counter()
    for fam in PC_FAMS:
        for r in runs[fam]:
            if r["seed"] in HELD:
                g = nearest(r["m"], cents, sd)
                pc_rows.append({"family": fam, "seed": r["seed"], "assigned": g})
                per[fam] += g == fam
    acc = sum(r["family"] == r["assigned"] for r in pc_rows) / max(1, len(pc_rows))
    pc_pass = acc >= 0.80 and all(per[x] >= 6 for x in PC_FAMS) and len(pc_rows) == 10 * len(PC_FAMS)
    gates = {c: S[c]["n_met"] <= NC - 3 for c in ("latin_bede", "italian_dante", "encrypted_bede")}
    gates["shuffled"] = (not S["shuffled"]["met"]["C10"]) and (not S["shuffled"]["met"]["R80/82"])
    instrument = pc_pass and all(gates.values()) and sanity

    # original rule
    def lean(x, y):
        if S[x]["n_met"] >= S[y]["n_met"] + 2 and S[x]["D_ci95_seed"][1] < S[y]["D_ci95_seed"][0]:
            return x
        return None
    a1, a2 = S["R1"]["n_met"] == NC, S["R2"]["n_met"] == NC
    if a1 and not a2:
        v = "R1 meets every certified constraint and R2 does not; the tie is broken in favour of Rank 1, for these implementations"
    elif a2 and not a1:
        v = "R2 meets every certified constraint and R1 does not; the tie is broken in favour of Rank 2, for these implementations"
    elif a1 and a2:
        v = "tie persists: both families meet every certified constraint"
    else:
        l12 = lean("R1", "R2") or lean("R2", "R1")
        v = "neither family meets all constraints as built; " + (f"Rank {l12[1]} is closer, not sufficient" if l12 else "tie persists (neither meets all)")
    if not instrument:
        v = "inconclusive (instrument); descriptive: " + v
    others = {}
    for a in ("R3", "R2cf"):
        others[a] = {b: {"meets_all": S[a]["n_met"] == NC, "lean": lean(a, b) or lean(b, a)} for b in ("R1", "R2")}

    # Gemini comparative rule
    def dseeds(name):
        return [seed_D(r["m"], tgt, sd) for r in sorted(runs[name], key=lambda r: r["seed"]) if r["seed"] not in HELD]

    def beats(a, b):
        da, db = dseeds(a), dseeds(b)
        share = float(np.mean([x < y for x, y in zip(da, db)]))
        budget = tuned[a]["eff_total"] <= tuned[b]["eff_total"]
        sep = a in boot and b in boot and boot[a]["ci95"][1] < boot[b]["ci95"][0]
        return {"share_lower_D": share, "budget_ok": budget, "page_ci_separated": sep,
                "wins": share >= 0.8 and budget and sep}
    pairs = {f"{a}>{b}": beats(a, b) for a in FAMS for b in FAMS if a != b}
    winners = [k for k, d in pairs.items() if d["wins"]]
    g12 = [k for k in winners if k in ("R1>R2", "R2>R1")]
    gem = {"viable": {fam: S[fam]["viable"] for fam in FAMS}, "pairs": pairs, "winners": winners,
           "R1_vs_R2": g12[0] if g12 else "tied / neither wins as built"}
    split = [k for k in M if S["R1"]["mean"][k] == S["R1"]["mean"][k] and S["R2"]["mean"][k] == S["R2"]["mean"][k]
             and abs(S["R1"]["mean"][k] - S["R2"]["mean"][k]) > 4 * sd[k]]
    chunk = {k: {"R2": S["R2"]["mean"][k], "R2cf": S["R2cf"]["mean"][k], "absz_R2": abs(S["R2"]["z"][k]),
                 "absz_R2cf": abs(S["R2cf"]["z"][k])} for k in M}
    out = {"verdict": v, "others": others, "gemini": gem, "instrument_valid": instrument, "sanity_gate": sanity,
           "posctrl": {"accuracy": acc, "per_family": dict(per), "pass": pc_pass, "rows": pc_rows},
           "control_gates": gates, "tuned": tuned, "summary": S, "page_boot": boot, "splitting_metrics": split,
           "chunk_contribution": chunk, "target_eval": tgt, "sd_half": sd,
           "neg_vs_pos": {n: {p: S[n]["n_met"] >= S[p]["n_met"] for p in FAMS} for n in ("N1", "N2", "N1_SET", "N2_SET") if n in S}}
    X.jdump(out, X.RES / "verdict.json")
    # figure: Pareto view
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6, 4))
        for fam in FAMS:
            ax.scatter(tuned[fam]["eff_total"], S[fam]["D"], s=40)
            ax.annotate(fam, (tuned[fam]["eff_total"], S[fam]["D"]), textcoords="offset points", xytext=(5, 3))
        ax.set_xscale("log")
        ax.set_xlabel("Voynich-FIT-derived numbers drawn on (log)")
        ax.set_ylabel("EVAL D (RMS capped z, 25 metrics)")
        ax.set_title("Round 107: fit vs fitted complexity")
        fig.tight_layout()
        fig.savefig(X.RES / "pareto.png", dpi=120)
    except Exception as e:  # noqa: BLE001
        print("figure skipped", e)
    # tables
    names = ["R1", "R2", "R2cf", "R3", "N1", "N2", "N1_SET", "N2_SET", "R1_alt", "R2_alt", "R2cf_alt", "R3_alt", "R1d", "R2w",
             "R2_pliny", "R2cf_pliny", "R3_pliny", "latin_bede", "italian_dante", "encrypted_bede", "timm", "shuffled", "voynich_FIT"]
    names = [n for n in names if n in S]
    main_n = [n for n in ("R1", "R2", "R2cf", "R3", "N1", "N2") if n in S]
    T = ["# Round 107 tables (generated by 1073_verdict.py)\n", f"Primary verdict (original rule, 14 constraints): **{v}**\n",
         f"Gemini rules: viable {gem['viable']}; R1 vs R2: {gem['R1_vs_R2']}; winners {winners}\n",
         f"Sanity gate (Voynich FIT meets >= {NC - 1}/{NC} against EVAL): {sanity} ({S['voynich_FIT']['n_met']}). "
         f"Positive control: {acc:.3f} {dict(per)}, pass {pc_pass}. Control gates: {gates}.\n",
         "## Constraints met (EVAL, seed mean within 2 sd_half)\n",
         "| constraint | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    for c in CON:
        T.append(f"| {c} | " + " | ".join("met" if S[n]["met"][c] else "miss" for n in names) + " |")
    T.append(f"| **met (of {NC})** | " + " | ".join(str(S[n]["n_met"]) for n in names) + " |")
    T.append(f"| metrics fitting (of {len(M)}) | " + " | ".join(str(S[n]["n_fit"]) for n in names) + " |")
    T.append("| D | " + " | ".join(f(S[n]["D"], 2) for n in names) + " |")
    T.append("| viable (Gemini) | " + " | ".join(str(S[n]["viable"]) for n in names) + " |")
    T += ["\n## Metric values (seed mean; z against sd_half; x = misses 2 sd_half)\n",
          "| metric | Voynich EVAL | sd_half | Voynich FIT | " + " | ".join(main_n) + " |", "|---" * (len(main_n) + 4) + "|"]
    for k in M:
        T.append(f"| {k} | {f(tgt[k])} | {f(sd[k])} | {f(ref['fit'][k])} | " +
                 " | ".join(f"{f(S[n]['mean'][k])} ({f(S[n]['z'][k], 1)}){'' if S[n]['fits'][k] else ' x'}" for n in main_n) + " |")
    T.append(f"| nwce (reported, original C10) | {f(tgt.get('nwce'))} | | {f(ref['fit'].get('nwce'))} | " + " | ".join(f(S[n]["nwce_reported"]) for n in main_n) + " |")
    T += ["\n## Share of seeds in which each metric fits\n", "| metric | " + " | ".join(main_n) + " |", "|---" * (len(main_n) + 1) + "|"]
    for k in M:
        T.append(f"| {k} | " + " | ".join(f(S[n]["seed_fit_share"][k], 2) for n in main_n) + " |")
    T += ["\n## Tuned settings, E1 arms and effective fitted parameters\n",
          "| family | tuned setting | FIT D | other-arm best | other-arm FIT D | effective Voynich-derived numbers | EVAL D | page-bootstrap D 95% |",
          "|---|---|---|---|---|---|---|---|"]
    for fam, d in tuned.items():
        pr = lambda p: json.dumps({a: (round(b, 3) if isinstance(b, float) else b) for a, b in p.items()})  # noqa: E731
        T.append(f"| {fam} | {pr(d['par'])} | {d['obj_fit']:.2f} | {pr(d['alt_par'])} | {d['alt_obj_fit']:.2f} | "
                 f"{d['eff_total']} ({json.dumps(d['eff_params']['own'])}) | {f(S[fam]['D'], 2)} | "
                 f"{(f(boot[fam]['ci95'][0], 2) + ' - ' + f(boot[fam]['ci95'][1], 2)) if fam in boot else 'nan'} |")
    T += ["\n## Gemini comparative rule (share of 30 paired seeds with lower D; budget; page CIs separated)\n",
          "| pair | share lower D | budget ok | CIs separated | wins |", "|---|---|---|---|---|"]
    for k, d in pairs.items():
        T.append(f"| {k} | {d['share_lower_D']:.2f} | {d['budget_ok']} | {d['page_ci_separated']} | {d['wins']} |")
    T += ["\n## Post-hoc descriptive arm (not preregistered): tolerance widened to max(2 sd_half, |Voynich FIT - Voynich EVAL|)\n",
          "| family | constraints met (of 14) | metrics fitting (of 25) | missed constraints |", "|---|---|---|---|"]
    for n in names:
        fitw = {k: (S[n]["mean"][k] == S[n]["mean"][k] and abs(S[n]["mean"][k] - tgt[k]) <= tol[k]) or
                   (k in X.ONE_SIDED and S[n]["mean"][k] == S[n]["mean"][k] and S[n]["mean"][k] >= tgt[k] - tol[k]) for k in M}
        metw = {c: all(fitw[k] for k in ms) for c, ms in CON.items()}
        T.append(f"| {n} | {sum(metw.values())} | {sum(fitw.values())} | {', '.join(c for c, v in metw.items() if not v)} |")
        out["posthoc_wide"] = out.get("posthoc_wide", {})
        out["posthoc_wide"][n] = {"n_met": int(sum(metw.values())), "missed": [c for c, v in metw.items() if not v]}
    X.jdump(out, X.RES / "verdict.json")
    T.append(f"\nMetrics splitting R1 and R2 by more than 4 sd_half: {split}")
    T.append(f"\nPositive control assignments: {collections.Counter((r['family'], r['assigned']) for r in pc_rows)}")
    (X.RES / "tables.md").write_text("\n".join(T) + "\n")
    print(v)
    print("gemini", gem["viable"], gem["R1_vs_R2"], winners)
    print("sanity", sanity, S["voynich_FIT"]["n_met"], "PC", acc, dict(per), "gates", gates)


if __name__ == "__main__":
    main()
