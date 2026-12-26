#!/usr/bin/env python3
"""Round 111 C1 validation gate: 120 seeded instances outside the dev pages, two blind passes.

python3 scripts111/1115_validation.py sample   -> results111/validation/sample.json (ids, no codes, no extractor output
                                                  in the sheets), sheets pass_A_*.png / pass_B_*.png (own shuffles)
python3 scripts111/1115_validation.py score    labels_A.json + labels_B.json -> results111/validation/validation.json
"""
import collections
import json
import pickle
import sys

import numpy as np
import cv2

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402

CEN = __import__("importlib").import_module("1111_census")
V = L.RES / "validation"
STRATA = [("sh", ("sh",), 40), ("ch", ("ch",), 40), ("bench_gallows", L.BENCH_G + ("@150",), 20),
          ("compare", L.COMPARE_X + L.COMPARE_G, 20)]


def sample():
    rows = L.hygiene112(pickle.load(open(L.WORK / "census_all.pkl", "rb")))     # own census output
    rng = np.random.default_rng(L.SEED + 5)
    pick = []
    for name, units, n in STRATA:
        c = [r for r in rows if r["unit"] in units and r["page"] not in L.DEV_PAGES]
        for i in rng.choice(len(c), n, replace=False):
            pick.append((name, c[i]))
    ids = rng.permutation(len(pick))
    items, tiles = [], {}
    cache = {}
    for (name, r), k in sorted(zip(pick, ids), key=lambda t: t[0][1]["page"]):
        vid = f"V{k:03d}"
        if r["page"] not in cache:
            cache.clear()
            D = np.load(L.MAIN / "results17" / "cache" / "dark" / f"{r['page']}.npz")
            cache[r["page"]] = CEN.rgb_frame(r["page"], float(D["theta"]), float(D["ty"]), D["d"].shape)[0]
        RGB = cache[r["page"]]
        xh, T = r["xh"], r["T"]
        x0, y0, x1, y1 = r["box"]
        X0, X1 = int(max(0, x0 - 1.6 * xh)), int(x1 + 1.6 * xh)
        Y0, Y1 = int(max(0, T - 2.4 * xh)), int(T + 1.6 * xh)
        t = cv2.cvtColor(RGB[Y0:Y1, X0:X1], cv2.COLOR_RGB2BGR)
        s = 4.0
        t = cv2.resize(t, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        cv2.rectangle(t, (int((x0 - X0) * s), int((max(y0, T) - Y0) * s)), (int((x1 - X0) * s), int((y1 - Y0) * s)), (0, 0, 230), 2)
        tiles[vid] = t
        items.append(dict(id=vid, stratum=name, page=r["page"], line=r["line"], uidx=r["uidx"], unit=r["unit"],
                          extractor=dict(present=r["present"], attached=r.get("disc", {}).get("attached"), pos=r.get("pos"),
                                         n_pieces=r.get("disc", {}).get("n_pieces")),
                          h112=dict(primary=r["h112"]["primary"], labels=r["h112"]["labels"], matched=r["h112"]["matched"])))
    V.mkdir(parents=True, exist_ok=True)
    L.dump(V / "sample.json", dict(note="ids are random; sheets show no EVA code and no extractor output", items=items))
    for tag, seed in (("A", 1), ("B", 2)):
        order = list(np.random.default_rng(L.SEED + 50 + seed).permutation(sorted(tiles)))
        for p in range(0, len(order), 12):
            ts = []
            for vid in order[p:p + 12]:
                t = cv2.resize(tiles[vid], (360, 300))
                t = cv2.copyMakeBorder(t, 24, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
                cv2.putText(t, vid, (6, 18), 0, 0.6, (0, 0, 0), 2)
                ts.append(t)
            ts += [np.full_like(ts[0], 255)] * ((-len(ts)) % 4)
            cv2.imwrite(str(V / f"pass_{tag}_{p // 12 + 1:02d}.png"), np.vstack([np.hstack(ts[i:i + 4]) for i in range(0, len(ts), 4)]))
    print(len(items), "items")


def kappa(a, b):
    a, b = list(a), list(b)
    if not a:
        return None
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return round((po - pe) / (1 - pe), 4) if pe < 1 else 1.0


def score():
    S = json.loads((V / "sample.json").read_text())["items"]
    A = json.loads((V / "labels_A.json").read_text())
    B = json.loads((V / "labels_B.json").read_text())
    out = dict(n=len(S), between_passes={}, extractor_vs_consensus={})
    for q in ("bench", "mark", "attach", "pos"):
        ids = [s["id"] for s in S if s["id"] in A and s["id"] in B and A[s["id"]].get(q) is not None and B[s["id"]].get(q) is not None]
        if q in ("attach", "pos"):
            ids = [i for i in ids if A[i].get("mark") == "yes" and B[i].get("mark") == "yes"]
        out["between_passes"][q] = dict(n=len(ids), kappa=kappa([A[i][q] for i in ids], [B[i][q] for i in ids]),
                                        agree=round(np.mean([A[i][q] == B[i][q] for i in ids]), 4) if ids else None)
    cons = {s["id"]: s for s in S if A.get(s["id"], {}).get("mark") == B.get(s["id"], {}).get("mark") and A.get(s["id"], {}).get("mark") in ("yes", "no")}
    ex = [("yes" if cons[i]["extractor"]["present"] else "no") for i in cons]
    hu = [A[i]["mark"] for i in cons]
    out["extractor_vs_consensus"]["presence"] = dict(n=len(cons), kappa=kappa(ex, hu), acc=round(np.mean([x == y for x, y in zip(ex, hu)]), 4),
                                                    confusion=dict(collections.Counter(f"ext_{x}|eye_{y}" for x, y in zip(ex, hu))))
    both = [i for i in cons if A[i]["mark"] == "yes" and cons[i]["extractor"]["present"] and A[i].get("attach") == B[i].get("attach")
            and A[i].get("attach") in ("attached", "detached")]
    out["extractor_vs_consensus"]["attachment"] = dict(n=len(both), acc=round(np.mean([(A[i]["attach"] == "attached") == bool(cons[i]["extractor"]["attached"]) for i in both]), 4) if both else None)
    bp = [i for i in cons if A[i]["mark"] == "yes" and cons[i]["extractor"]["present"] and A[i].get("pos") == B[i].get("pos")]
    out["extractor_vs_consensus"]["position"] = dict(n=len(bp), acc=round(np.mean([A[i]["pos"] == cons[i]["extractor"]["pos"] for i in bp]), 4) if bp else None)
    notbench = [s for s in S if s["stratum"] in ("sh", "ch") and A.get(s["id"], {}).get("bench") == "no" and B.get(s["id"], {}).get("bench") == "no"]
    out["alignment_error_rate_sh_ch"] = round(len(notbench) / sum(1 for s in S if s["stratum"] in ("sh", "ch")), 4)
    pr = out["extractor_vs_consensus"]
    out["gate"] = dict(presence_kappa_ge_0_6=bool((pr["presence"]["kappa"] or 0) >= 0.6),
                       attachment_acc_ge_0_75=bool((pr["attachment"]["acc"] or 0) >= 0.75))
    out["gate"]["pass"] = out["gate"]["presence_kappa_ge_0_6"] and out["gate"]["attachment_acc_ge_0_75"]
    # by stratum: eye mark rate
    out["eye_mark_rate_by_stratum"] = {st: round(np.mean([A[s["id"]]["mark"] == "yes" and B[s["id"]]["mark"] == "yes" for s in S if s["stratum"] == st]), 4)
                                       for st, _, _ in STRATA}
    # round-112 labels against the blind eye consensus on marks (D5 context)
    hx = collections.Counter()
    for s_ in S:
        i = s_["id"]
        if i in cons and s_.get("h112", {}).get("matched"):
            hx[(("INTRUSION" in s_["h112"]["labels"]), A[i]["mark"], bool(s_["extractor"]["present"]))] += 1
    out["h112_intrusion_vs_eye"] = {f"intrusion={a}|eye_mark={b}|extractor_mark={c}": n for (a, b, c), n in sorted(hx.items())}
    L.dump(V / "validation.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]]()
