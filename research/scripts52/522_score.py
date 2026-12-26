#!/usr/bin/env python3
"""Round 52 Voynich and negative controls (runs only if the gate in pc_gate.json passed).

Writes results52/voynich.json and results52/negatives.json.
"""
import sys, json, time, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common52 as C
import importlib.util

_sp = importlib.util.spec_from_file_location("c521", pathlib.Path(__file__).resolve().parent / "521_controls.py")
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)

NAMED = ["s", "y", "r", "l", "o", "daiin"]
CORPORA = ["voynich", "timm", "shuffled", "bede_nopunct", "dante_nopunct"]


def build(name):
    if name in ("voynich", "timm", "shuffled"):
        return C.voy_corpus(name), True
    text = name.split("_")[0]
    return C.layout(C.encode(C.excerpt(text, 0), "none"), 0), False


def task(args):
    name, fam = args
    t0 = time.time()
    corp, voylike = build(name)
    P = C.Prep(corp)
    rows = M.score_corpus(P, fam, extra=NAMED if voylike else (), gfinal=voylike, seed=0)
    return {"corpus": name, "family": fam, "n_tokens": P.n, "rows": rows, "secs": time.time() - t0}


def main():
    gate = json.load(open(C.RES / "pc_gate.json"))
    if not gate["gate_pass"]:
        print("gate failed: Voynich is not scored (prereg rule)")
        return
    log = open(C.RES / "run_log.txt", "a")
    log.write(f"[522] {time.ctime()} start\n")
    tasks = [(c, f) for c in CORPORA for f in ("word", "glyph")]
    with mp.Pool(C.WORKERS) as pool:
        res = pool.map(task, tasks)
    for r in res:
        log.write(f"[522] {r['corpus']} {r['family']} {r['secs']:.0f}s\n")
    by = {(r["corpus"], r["family"]): r for r in res}
    neg = {}
    blocked = {}
    for fam in ("word", "glyph"):
        bl = []
        for c in ("timm", "shuffled"):
            cert = [x["item"] for x in by[(c, fam)]["rows"] if x["certifiable"]]
            if cert:
                bl.append({c: cert})
        blocked[fam] = bl
    for c in CORPORA[1:]:
        neg[c] = {fam: {"certifiable": [x["item"] for x in by[(c, fam)]["rows"] if x["certifiable"]],
                        "top3": [x["item"] for x in by[(c, fam)]["rows"][:3]],
                        "rows": by[(c, fam)]["rows"]} for fam in ("word", "glyph")}
    voy = {}
    for fam in ("word", "glyph"):
        rows = by[("voynich", fam)]["rows"]
        for x in rows:
            x["certified"] = bool(x["certifiable"] and not blocked[fam])
            x["label"] = ("certified punctuation-like" if x["certified"] else
                          ("candidate, not certified" if x["rank"] <= 3 else ""))
        voy[fam] = {"rows": rows, "blocked_by_negatives": blocked[fam],
                    "top3": [x["item"] for x in rows[:3]],
                    "certified": [x["item"] for x in rows if x["certified"]]}
    C.jdump(voy, C.RES / "voynich.json")
    C.jdump(neg, C.RES / "negatives.json")
    log.write(f"[522] {time.ctime()} done\n")
    for fam in ("word", "glyph"):
        print(fam, "top3", voy[fam]["top3"], "certified", voy[fam]["certified"], "blocked", blocked[fam])


if __name__ == "__main__":
    main()
