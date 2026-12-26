#!/usr/bin/env python3
"""Round 62 verdict (prereg PREREG62_DENOMINATIONS.md). Reads results62/*.json, writes verdict.json."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common62 as C  # noqa: E402

R = C.RES
pc = json.load(open(R / "controls_positive.json"))
vo = json.load(open(R / "voynich.json"))
sc = json.load(open(R / "standard_controls.json"))
cul, sim = pc["culpeper"], pc["simulation"]
sim_ok = all(sim["pass"].values())
ctrl = cul["pass"]
m = vo["main"]
raw = {}
if ctrl["P1b"]:
    raw["P1b_all"] = m["P1b_all"]["p_one_sided"]
    raw["P1b_d"] = m["P1b_d"]["p_one_sided"]
if ctrl["P2"]:
    raw["P2"] = m["P2"]["p_one_sided"]
if ctrl["P3"]:
    raw["P3"] = m["P3"]["_min_adj_p"] if any(m["P3"][f"tier{k}"]["pass_shuffle_z3"] for k in (1, 2, 3)) else 1.0
adj = C.holm(raw) if raw else {}
passed = {k: adj[k] < C.ALPHA for k in adj}
groups = {"P1b": passed.get("P1b_all", False) or passed.get("P1b_d", False),
          "P2": passed.get("P2", False), "P3": passed.get("P3", False)}


def false_pass(name, r):
    out = {}
    for k in ("P1b_all", "P1b_d", "P2"):
        if k in r and "p_one_sided" in r[k]:
            out[k] = r[k]["p_one_sided"] < C.ALPHA
    if "P3" in r:
        out["P3"] = r["P3"]["_pass"]
    return out


std = {n: false_pass(n, sc[n]) for n in ("latin_bede", "italian_dante", "encrypted_bede", "timm",
                                         "shuffled_within_page")}
not_specific = []
for k in ("P2", "P3"):
    if groups[k] and any(std[n].get(k) for n in std):
        not_specific.append(k)
if groups["P1b"] and any(std[n].get("P1b_all") or std[n].get("P1b_d") for n in
                         ("latin_bede", "italian_dante", "encrypted_bede", "timm")):
    not_specific.append("P1b")
npass = sum(1 for k, v in groups.items() if v and k not in not_specific)
verdict = ("supported (denomination-like text behaviour)" if npass >= 2 else
           "partly supported" if npass == 1 else "not supported")
out = {"simulation_pipeline_ok": sim_ok, "simulation_pass": sim["pass"],
       "positive_control_pass": ctrl, "uninformative": [k for k, v in ctrl.items() if not v],
       "voynich_raw_p": raw, "voynich_holm": adj, "voynich_pass": groups,
       "standard_control_passes": std, "not_specific": not_specific, "verdict": verdict}
C.dump("verdict.json", out)
print(json.dumps(out, indent=1))
