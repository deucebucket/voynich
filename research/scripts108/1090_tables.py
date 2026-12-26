#!/usr/bin/env python3
"""Assemble the round-108 tables from results108/score_*.json, control108.json, heads_*.json, lm_*.json,
train_*.json, clipping108.json.  Picks the best configuration on validation CER only.
Writes results108/tables108.md and results108/summary108.json."""
import json

import common108 as C

RUNS = ["full", "noline", "nodata", "noaug", "nosyn", "nomodel"]
LABEL = {"v1pub": "v1 as published (round 46)", "v1map": "v1 on corrected lines (no retraining)",
         "full": "v2 FULL", "noline": "FULL - LINE", "nodata": "FULL - DATA", "noaug": "FULL - AUG",
         "nosyn": "FULL - SYN", "nomodel": "FULL - MODEL", "syn_big": "synthetic checkpoint only (no real lines)",
         "null0": "N1 null 0", "null1": "N1 null 1", "null2": "N1 null 2"}


def S(reader):
    f = C.RESULTS / f"score_{reader.replace('+', '_')}.json"
    return json.loads(f.read_text()) if f.exists() else None


def fmt(x, nd=3):
    return "-" if x is None else f"{x:.{nd}f}"


def ci(c):
    return f"[{c[0]:.3f}, {c[1]:.3f}]"


def row(name, s):
    t = s["test"]
    d = t["zl_sp"]
    w = s["test_without_f35r_f57r"]["zl_sp"]
    diff = f"{d['diff_v1_minus_this']:+.3f} {ci(d['diff_ci95'])}" if "diff_v1_minus_this" in d else "-"
    return (f"| {name} | {fmt(s.get('val', {}).get('cer_zl_sp'))} | **{d['cer']:.3f}** {ci(d['ci95'])} | {diff} | "
            f"{t['zl_glyph']['cer']:.3f} | {t['rf_fold_glyph']['cer']:.3f} | {w['cer']:.3f} | {t['word_acc_zl']:.3f} |")


def main():
    out, summ = [], {}
    cands = {r: S(r) for r in RUNS}
    cands = {r: s for r, s in cands.items() if s}
    heads = {}
    for r in cands:
        f = C.RESULTS / f"heads_{r}.json"
        if f.exists():
            heads[r] = json.loads(f.read_text())
    pool = dict(cands)
    for r, h in heads.items():
        s = S(r + "+heads")
        if s:
            pool[r + "+heads"] = s
    best = min(pool, key=lambda r: pool[r]["val"]["cer_zl_sp"]) if pool else None
    summ["best_greedy"] = best
    lm_best = None
    if best:
        f = C.RESULTS / f"lm_{best.replace('+', '_')}.json"
        if f.exists():
            lm = json.loads(f.read_text())
            lm_best = best + "@lm"
            summ["lm"] = dict(picked=lm["picked"], val_greedy=lm["val_greedy_cer"])
    out.append("## v1 vs v2 (test: round 46's 18 pages, 257 lines; CER vs ZL with spaces unless stated; "
               "95% page-bootstrap CIs; diff = CER(v1 as published) - CER(this), paired)\n")
    out.append("| reader | val CER | test CER vs ZL | diff vs v1 | glyph-only | vs RF1b folded (glyph) | without f35r/f57r | word acc |")
    out.append("|---|---|---|---|---|---|---|---|")
    for r in ["v1pub", "v1map"] + RUNS + [k for k in pool if k.endswith("+heads")] + ([lm_best] if lm_best else []) + \
            (["v1map@lm"] if S("v1map@lm") else []):
        s = S(r)
        if s:
            nm = LABEL.get(r, r.replace("+heads", " + HEADS").replace("@lm", " + LM (ZL-trained)"))
            if r == best:
                nm += " (best on validation)"
            out.append(row(nm, s))
    out.append("")
    # controls
    out.append("## Controls\n")
    ctl = C.RESULTS / "control108.json"
    if ctl.exists():
        c = json.loads(ctl.read_text())
        out.append(f"- C1 Lima prints: CER {c['cer']:.3f} {ci(c['ci95'])} (glyph-only {c['cer_glyph_only']:.3f}); "
                   f"rule <= 0.15: {'pass' if c['passed'] else 'FAIL'} (round 46: 0.057).")
        summ["c1"] = c
    nulls = {}
    for k in ("null0", "null1", "null2"):
        s = S(k)
        if s:
            nulls[k] = s["test"]["zl_sp"]["cer"]
    if nulls and best:
        b = pool[best]["test"]["zl_sp"]["cer"]
        ok = all(v >= 0.60 and v >= 2 * b for v in nulls.values())
        out.append(f"- N1 training nulls: " + ", ".join(f"{k} {v:.3f}" for k, v in nulls.items()) +
                   f"; rule each >= 0.60 and >= 2 x best ({2 * b:.3f}): {'pass' if ok else 'FAIL'}.")
        summ["n1"] = dict(cer=nulls, passed=ok)
    if best:
        n2 = pool[best]["n2"]
        out.append(f"- N2 evaluation null (30 seeds), best: real {n2['real']:.3f}, null mean {n2['null_mean']:.3f} "
                   f"sd {n2['null_sd']:.4f} min {n2['null_min']:.3f}, z = {n2['z']:.0f}, ratio {n2['ratio']:.2f}; "
                   f"below every seed: {n2['below_all']}.")
        summ["n2"] = n2
    s = S("syn_big")
    if s:
        out.append(f"- Synthetic checkpoint read without real fine-tuning (descriptive): CER {s['test']['zl_sp']['cer']:.3f}.")
    out.append("")
    # training
    out.append("## Training runs\n")
    out.append("| run | train lines | best val CER | best epoch | epochs run |")
    out.append("|---|---|---|---|---|")
    for r in RUNS + ["null0", "null1", "null2", "ctl"]:
        f = C.RESULTS / f"train_{r}.json"
        if f.exists():
            t = json.loads(f.read_text())
            out.append(f"| {r} | {t['n_train']} | {t['best_val_cer']:.3f} | {t['best_epoch']} | {t['epochs_run']} |")
    out.append("")
    if heads:
        out.append("## Per-scribe heads (validation CER)\n")
        for r, h in heads.items():
            out.append(f"- {r}: hands {h['hands']}, without {h['val_cer_without']:.4f}, with {h['val_cer_with']:.4f}, kept: {h['kept']}")
        out.append("")
    # per stratum & units for best
    if best:
        b = pool[best]
        v1 = S("v1pub")
        out.append("## Per stratum (CER vs ZL)\n")
        out.append("| stratum | v1 | best v2 | lines |")
        out.append("|---|---|---|---|")
        for k, v in b["strata"].items():
            out.append(f"| {k} | {v1['strata'][k]['cer']:.3f} | {v['cer']:.3f} | {v['lines']} |")
        out.append("")
        out.append("## Per unit (recall vs ZL, all 18 test pages)\n")
        out.append("| unit | n | v1 recall | v2 recall |")
        out.append("|---|---|---|---|")
        for u, v in b["units"]["per_unit"].items():
            if v["n"] >= 3:
                out.append(f"| {u} | {v['n']} | {v1['units']['per_unit'].get(u, {}).get('recall', float('nan')):.3f} | {v['recall']:.3f} |")
        out.append("")
        out.append("Top confusions (ZL -> v2): " + ", ".join(f"{a}->{b_} {n}" for a, b_, n in b["units"]["top_confusions"][:15]))
        out.append("")
        out.append("## Remaining errors of the best v2 (O7)\n")
        tot = b["units"]["edits"]
        out.append("| type | edits | share |")
        out.append("|---|---|---|")
        for k, n in b["units"]["error_types"].items():
            out.append(f"| {k} | {n} | {n / tot:.3f} |")
        out.append(f"\nLine-edge deletion runs: v1 {v1['units']['edge_share']:.3f} of edits, v2 {b['units']['edge_share']:.3f}.")
        summ["best_test"] = b["test"]
    cl = json.loads((C.RESULTS / "clipping108.json").read_text())
    out.append("\n## Clipping fraction (O4)\n")
    out.append(f"- Test lines: round 46 published crops {cl['test']['published_r46']['share']:.3f}, round 46 rule at the "
               f"map row {cl['test']['r46_rule_at_map_row']['share']:.3f}, v2 crops {cl['test']['v2']['share']:.3f}.")
    out.append(f"- All mapped lines: round 46 rule {cl['all_mapped']['r46_rule_at_map_row']['share']:.3f}, v2 "
               f"{cl['all_mapped']['v2']['share']:.3f}.")
    (C.RESULTS / "tables108.md").write_text("\n".join(out) + "\n")
    C.dump(C.RESULTS / "summary108.json", summ)
    print("\n".join(out))


if __name__ == "__main__":
    main()
