#!/usr/bin/env python3
"""Markdown tables for REPORT19R.md from results19r/eval_19r_{doubling,step}.json (read-only)."""
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
which = sys.argv[1]
path = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "results19r" / f"eval_19r_{which}.json"
doc = json.load(open(path))
cells = [c for c in doc["cells"] if not c.get("not_applicable")]
CTRL = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted", "timm_generated", "voynich_shuffled"]


def f(v, nd=3):
    return "-" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


H = lambda cols: ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]  # noqa: E731
out = []
extra = ["anchors", "n_anchors"] if which == "step" else ["spaces"]
cols = ["transcription"] + extra + ["stratum", "statistic", "n", "pilot", "observed", "null mean", "ratio", "z", "p_emp", "p_holm all"]
out.append("## Cells\n")
out += H(cols)
for c in cells:
    vals = [c["transcription"]] + [str(c.get(k)) for k in extra] + [c["stratum"], c["statistic"], str(c.get("n_items")),
            "pilot" if c.get("pilot") else "", f(c.get("observed")), f(c.get("null_mean")), f(c.get("ratio"), 2),
            f(c.get("z"), 1), f(c.get("p_emp"), 4), f(c.get("p_holm"), 4)]
    out.append("| " + " | ".join(vals) + " |")
main_stat = "doubles" if which == "doubling" else "ll_step_minus_decay"
out.append(f"\n## Control z for {main_stat}, stratum all\n")
out += H(["transcription"] + extra + CTRL)
for c in cells:
    if c["statistic"] == main_stat and c["stratum"] == "all":
        out.append("| " + " | ".join([c["transcription"]] + [str(c.get(k)) for k in extra] + [f(c["controls"][k].get("z"), 1) for k in CTRL]) + " |")
out.append("\n## Planted controls (30 seeds per effect)\n")
for name, cur in doc["power"].items():
    out.append(f"\n**{name}**: min detectable effect {cur['min_detectable_effect']}; false-positive rate effect 0 = "
               f"{f(cur['false_positive']['rate'])}; negatives " + ", ".join(f"{k} {f(v['rate'])}" for k, v in cur["negatives"].items()) + "\n")
    out += H(["effect", "detected", "rate", "Wilson 95%", "mean z"])
    for r in cur["curve"]:
        zs = [x for x in r.get("planted_stat", []) if x is not None]
        out.append(f"| {r['effect']} | {r['detected']}/{r['n_seeds']} | {f(r['rate'], 2)} | {f(r['wilson_lo'], 2)}-{f(r['wilson_hi'], 2)} | {f(sum(zs) / len(zs) if zs else None, 1)} |")
out.append("\n## Gates\n")
out += H(["gate", "status", "runs", "failed runs"])
for g, v in doc["gates"]["gates"].items():
    out.append(f"| {g} | {v['status']} | {v['n_runs']} | {', '.join(map(str, v['failed_runs']))} |")
out.append("\n## Verdict\n\n```\n" + json.dumps(doc["verdict"], indent=1) + "\n```")
print("\n".join(out))
