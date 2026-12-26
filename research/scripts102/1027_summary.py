#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 102: tables from the part-B job log (gate B, controls, Voynich inventory ranking with z and Holm).
python3 scripts102/1027_summary.py  -> results102/inventories.json, results102/inventory_table.md"""
import collections
import json
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402

JOBS = K.RES / "work" / "jobs_B.jsonl"
SEC = ["H2", "types", "mdl_bits", "pos_sharp", "line_start_js", "line_end_js", "currier_sep"]
NAMES = {"C1": "de-carved dch/tch/sch/pch/fch (review 3)", "C2": "round-8 S1", "C3": "round-8 S2 (+iin, aiin)",
         "C4": "round-8 S3 (+qo, eey)", "C5": "i-runs counted (ii, iii)", "C6": "e-runs counted (ee, eee)",
         "M1": "a = o", "M2": "r = s", "M3": "ch = sh", "M4": "e = c", "M5": "i-strokes collapsed (i = ii = iii)",
         "M6": "k = t, cth = ckh", "M7": "p = f, cph = cfh", "M8": "t = p, cth = cph (Owner)",
         "M9": "k = f, ckh = cfh (Owner)", "M10": "t = p and k = f (Owner)", "M11": "t = f, cth = cfh",
         "M12": "k = p, ckh = cph", "M13": "a = o, r = s, e = c", "M14": "ch = sh, cth = ckh = cph = cfh",
         "M15": "A-merge (part A least separable pairs)", "M16": "behaviour merges (addendum A2)"}


def load():
    rows = [json.loads(line) for line in JOBS.open()]
    idx = {}
    for r in rows:
        idx[(r["tid"], r["tag"], r.get("hand"))] = r
    return rows, idx


def gate_b(rows, idx):
    out = {}
    for tid in sorted({r["tid"] for r in rows if r["tid"].startswith("pc:")}):
        rs = [r for r in rows if r["tid"] == tid and not r.get("hand")]
        cand = {r["tag"]: r["bits"] for r in rs if not r["tag"].startswith("null")}
        null = [r["bits"] for r in rs if r["tag"].startswith("null:TRUE")]
        if "identity" not in cand or "TRUE" not in cand:
            continue
        ide = cand["identity"]
        z = K.zsumm(cand["TRUE"], null)
        singles = {k: v - ide for k, v in cand.items() if k.startswith("true:")}
        wrong = {k: v - ide for k, v in cand.items() if k.startswith("wrong:")}
        lowest = min(cand, key=cand.get)
        ok = lowest == "TRUE" and z["z"] <= -3 and all(v <= 0 for v in singles.values()) and all(v > 0 for v in wrong.values())
        out[tid] = dict(identity=ide, TRUE=cand["TRUE"], delta_TRUE=cand["TRUE"] - ide, null=z, lowest=lowest,
                        singles_delta=singles, wrong_delta=wrong, n_true_groups=len(singles), passed=bool(ok))
    return dict(texts=out, gate_B_pass=bool(out) and all(v["passed"] for v in out.values()))


def controls(rows):
    out = {}
    for tid in sorted({r["tid"] for r in rows if r["tid"].startswith("ctl:")}):
        rs = [r for r in rows if r["tid"] == tid]
        ide = next((r["bits"] for r in rs if r["tag"] == "identity"), None)
        if ide is None:
            continue
        d = {r["tag"].split(":", 1)[1]: r["bits"] - ide for r in rs if r["tag"].startswith("randpair")}
        out[tid[4:]] = dict(identity=ide, n_pairs=len(d), false_support=sum(v <= 0 for v in d.values()) / max(len(d), 1),
                            delta_mean=float(np.mean(list(d.values()))), delta_min=float(min(d.values())),
                            best_pairs=sorted(d.items(), key=lambda kv: kv[1])[:5])
    return out


def voynich(rows, idx):
    sets = {}
    for c in ("C1", "C2", "C3", "C4", "C5", "C6"):
        real = idx.get((f"voy:{c}", f"carve:{c}", None))
        ref = idx.get(("voy:C0", "carve:C0", None))
        null = [r for r in rows if r["tag"].startswith(f"nullcarve:N{c}_") and not r.get("hand")]
        if real and ref and null:
            sets[c] = dict(kind="carving", real=real, ref=ref, null=null,
                           hand_real={h: idx.get((f"voy:{c}", f"carve:{c}", h)) for h in "12345"},
                           hand_ref={h: idx.get(("voy:C0", "carve:C0", h)) for h in "12345"})
    for m in [f"M{i}" for i in range(1, 17)]:
        tid = "voy:C5" if m == "M5" else "voy:C1"
        real = idx.get((tid, f"merge:{m}", None))
        ref = idx.get(("voy:C5", "carve:C5", None)) if m == "M5" else idx.get(("voy:C1", "identity:C1", None))
        null = [r for r in rows if r["tid"] == tid and r["tag"].startswith(f"null:{m}:") and not r.get("hand")]
        if real and ref and null:
            hr = {h: idx.get((tid, f"merge:{m}", h)) for h in "12345"}
            href = {h: (idx.get(("voy:C5", "carve:C5", h)) if m == "M5" else idx.get(("voy:C1", "identity:C1", h)))
                    for h in "12345"}
            sets[m] = dict(kind="merge", real=real, ref=ref, null=null, hand_real=hr, hand_ref=href)
    table = {}
    for s, v in sets.items():
        z = K.zsumm(v["real"]["bits"], [r["bits"] for r in v["null"]])
        hd = {h: (v["hand_real"][h]["bits"] - v["hand_ref"][h]["bits"]) if v["hand_real"].get(h) and v["hand_ref"].get(h) else None
              for h in "12345"}
        sec = {}
        for k in SEC:
            rv = (v["real"].get("sec") or {}).get(k)
            nv = [r["sec"][k] for r in v["null"] if r.get("sec") and r["sec"].get(k) is not None]
            if rv is not None and len(nv) >= 5:
                zz = K.zsumm(rv, nv)
                sec[k] = dict(real=rv, null_mean=zz["null_mean"], z=zz["z"])
        table[s] = dict(name=NAMES.get(s, s), kind=v["kind"], bits=v["real"]["bits"], ref_bits=v["ref"]["bits"],
                        delta=v["real"]["bits"] - v["ref"]["bits"], **{k: z[k] for k in ("null_mean", "null_sd", "z",
                        "ratio", "p_emp", "p_norm", "n_null")}, hand_delta=hd, secondary=sec,
                        hand_delta_sd=float(np.std([x for x in hd.values() if x is not None])))
    hp = K.holm({s: t["p_norm"] for s, t in table.items()})
    for s, t in table.items():
        t["holm"] = hp[s]
        same = [t["hand_delta"][h] for h in "123" if t["hand_delta"][h] is not None]
        consistent = len(same) == 3 and (all(x <= 0 for x in same) if t["delta"] <= 0 else all(x > 0 for x in same))
        t["hands_123_consistent"] = bool(consistent)
        if t["holm"] < 0.05 and t["delta"] <= 0 and consistent:
            t["verdict"] = "supported"
        elif t["holm"] < 0.05 and t["delta"] > 0:
            t["verdict"] = "better than chance, not better than EVA"
        else:
            t["verdict"] = "not supported"
    return table


def md(table):
    lines = ["| set | change | bits/word | reference | Delta | null mean (sd) | z | p | Holm | hands 1/2/3 Delta | verdict |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, t in sorted(table.items(), key=lambda kv: kv[1]["delta"]):
        hd = " / ".join(f"{t['hand_delta'][h]:+.3f}" if t["hand_delta"][h] is not None else "-" for h in "123")
        lines.append(f"| {s} | {t['name']} | {t['bits']:.4f} | {t['ref_bits']:.4f} | {t['delta']:+.4f} | "
                     f"{t['null_mean']:.4f} ({t['null_sd']:.4f}) | {t['z']:+.1f} | {t['p_norm']:.2g} | {t['holm']:.2g} | "
                     f"{hd} | {t['verdict']} |")
    return "\n".join(lines)


if __name__ == "__main__":
    rows, idx = load()
    res = dict(gate_B=gate_b(rows, idx), controls=controls(rows), voynich=voynich(rows, idx))
    K.dump(K.RES / "inventories.json", res)
    (K.RES / "inventory_table.md").write_text(md(res["voynich"]) + "\n")
    print(json.dumps(res["gate_B"], indent=1)[:3000])
    print(json.dumps(res["controls"], indent=1)[:2000])
    print(md(res["voynich"]))
