#!/usr/bin/env python3
"""Markdown tables for REPORT14R.md from results14r/eval_14r.json (read-only)."""
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "results14r" / "eval_14r.json"
doc = json.load(open(path))
cells = [c for c in doc["cells"] if not c.get("not_applicable")]


def f(v, nd=3):
    return "-" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


def row(c, with_controls=False):
    cells_ = [c["transcription"], c["spaces"], c["stratum"], c["statistic"], str(c.get("n_items")),
              str(c.get("power_status", {}).get("size", "")), "pilot" if c.get("pilot") else "",
              f(c.get("observed")), f(c.get("null_mean")), f(c.get("z"), 1), f(c.get("p_emp"), 4),
              f(c.get("p_holm_primary"), 4) if c.get("primary") else "", f(c.get("p_holm"), 4)]
    if with_controls:
        cells_ += [f(c["controls"][k].get("z"), 1) for k in CTRL]
    return "| " + " | ".join(cells_) + " |"


CTRL = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted", "timm_generated", "voynich_shuffled"]
head = ["transcription", "spaces", "stratum", "statistic", "tokens", "P_first starts", "", "observed", "null mean", "z",
        "p_emp", "p_holm primary", "p_holm all"]
out = []
H = lambda cols: ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]  # noqa: E731
out.append("## Primary cells (ZL, split, once_pi)\n")
out += H(head)
out += [row(c) for c in cells if c.get("primary")]
for title, flt in (("once_pi, every cell", lambda c: c["statistic"] == "once_pi" and not c.get("primary")),
                   ("once_strip (descriptive residual)", lambda c: c["statistic"] == "once_strip")):
    out.append(f"\n## {title}\n")
    out += H(head)
    out += [row(c) for c in cells if flt(c)]
out.append("\n## Control z for once_pi (stratum all)\n")
out += H(["transcription", "spaces"] + CTRL)
for c in cells:
    if c["statistic"] == "once_pi" and c["stratum"] == "all":
        out.append("| " + " | ".join([c["transcription"], c["spaces"]] + [f(c["controls"][k].get("z"), 1) for k in CTRL]) + " |")
out.append("\n## Natural-segmentation language controls (once_pi vs within-page null, 1,000 draws)\n")
out += H(["text", "paragraph starts", "observed", "null mean", "z", "p_emp"])
for k, r in doc.get("natural_controls", {}).items():
    out.append(f"| {k} | {r['n_paragraph_starts']} | {f(r['observed'])} | {f(r['null_mean'])} | {f(r['z'], 1)} | {f(r['p_emp'], 4)} |")
out.append("\n## Planted controls (30 seeds per effect; detection = z > 4 vs 200-draw within-page null)\n")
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
