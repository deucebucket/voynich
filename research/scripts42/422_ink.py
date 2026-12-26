#!/usr/bin/env python3
"""Round 42 Part 2c: ink darkness / colour per page and per scribe from the page photographs
(round-24 classifier, scripts24/paintlib24.classify unchanged).  CPU only, 8 workers.
Writes results42/ink_pages.json, ink.json."""
import sys, pathlib, re, json, math, itertools, collections
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts24"))
import numpy as np
import multiprocessing as mp
import common42 as C  # noqa: E402

MEASURES = ["dL", "chroma", "hue", "L"]


def measure(args):
    label, path = args
    import paintlib24 as P
    rgb = P.load_rgb(C.BASE / path)
    d = P.classify(rgb)
    ink = (d["cls"] == P.INK)
    H = ink.shape[0]
    rows = np.nonzero(d["mask"].any(1))[0]
    mid = int((rows.min() + rows.max()) / 2) if len(rows) else H // 2
    da = d["lab"][..., 1] - d["field"][..., 1]
    db = d["lab"][..., 2] - d["field"][..., 2]

    def stats(m):
        if m.sum() < 200:
            return None
        a, b = float(np.median(da[m])), float(np.median(db[m]))
        return {"dL": float(np.median(d["dL"][m])), "chroma": float(np.median(d["C"][m])),
                "hue": float(math.degrees(math.atan2(b, a))), "L": float(np.median(d["lab"][..., 0][m])),
                "n_px": int(m.sum())}
    top = ink.copy(); top[mid:] = False
    bot = ink.copy(); bot[:mid] = False
    return label, {"all": stats(ink), "top": stats(top), "bottom": stats(bot)}


def mean_diff_perm(vals_a, vals_b, n_perm=C.N_PERM, seed=C.SEED):
    a, b = np.asarray(vals_a, float), np.asarray(vals_b, float)
    allv = np.concatenate([a, b]); na = len(a)
    obs = a.mean() - b.mean()
    rng = np.random.default_rng(seed)
    tot = math.comb(len(allv), na)
    if tot <= n_perm:
        null = np.array([allv[list(c)].mean() - np.delete(allv, list(c)).mean()
                         for c in itertools.combinations(range(len(allv)), na)])
        p = float(np.mean(np.abs(null) >= abs(obs) - 1e-12))
    else:
        null = np.empty(n_perm)
        for i in range(n_perm):
            pm = rng.permutation(allv)
            null[i] = pm[:na].mean() - pm[na:].mean()
        p = float((1 + np.sum(np.abs(null) >= abs(obs) - 1e-12)) / (n_perm + 1))
    return {"a": float(a.mean()), "b": float(b.mean()), "D": float(obs), "p": p,
            "z": float((obs - null.mean()) / null.std()) if null.std() > 0 else None, "n_a": na, "n_b": len(b)}


def main():
    pm = json.load(open(C.BASE / "data24" / "paint_map.json"))["pages"]
    zh = C.zl_headers()
    v = C.voynich()
    meta = {}
    for t in v:
        meta.setdefault(t["pg"], (t["hd"], t["se"], t["cu"]))
    jobs, page_info = [], {}
    for label, x in pm.items():
        if not re.match(r"^f\d+[rv]$", label):
            continue
        subs = [p for p in zh if p == label or re.match(re.escape(label) + r"\d+$", p)]
        hands = {zh[p].get("H") for p in subs}
        if len(hands) != 1:
            continue
        h = hands.pop()
        if h not in C.HANDS:
            continue
        inm = [meta[p] for p in subs if p in meta]
        se = inm[0][1] if inm else None
        cu = inm[0][2] if inm else zh[subs[0]].get("L")
        page_info[label] = {"hand": h, "section": se, "cu": cu, "zl_pages": subs, "illustration": zh[subs[0]].get("I")}
        jobs.append((label, x["image"]))
    with mp.Pool(8) as pool:
        res = dict(pool.map(measure, jobs))
    for k in res:
        res[k].update(page_info[k])
    C.dump("ink_pages.json", res)
    ok = {k: r for k, r in res.items() if r["all"] and r["top"] and r["bottom"]}
    out = {"n_pages": len(ok), "reliability": {}, "per_hand": {}, "tests": {}}
    usable = []
    for m in MEASURES:
        a = np.array([r["top"][m] for r in ok.values()]); b = np.array([r["bottom"][m] for r in ok.values()])
        rr = float(np.corrcoef(a, b)[0, 1])
        out["reliability"][m] = rr
        if rr >= 0.5:
            usable.append(m)
    out["usable_measures"] = usable
    cells = {"herbal_B": lambda r: r["section"] == "herbal" and r["cu"] == "B",
             "herbal_A": lambda r: r["section"] == "herbal" and r["cu"] == "A",
             "stars": lambda r: r["section"] == "stars", "biological": lambda r: r["section"] == "biological",
             "pharmaceutical": lambda r: r["section"] == "pharmaceutical",
             "cosmological": lambda r: r["section"] == "cosmological", "any": lambda r: True}
    for h in C.HANDS:
        out["per_hand"][h] = {}
        for cn, fn in cells.items():
            rs = [r for r in ok.values() if r["hand"] == h and fn(r)]
            if rs:
                out["per_hand"][h][cn] = {"pages": len(rs), **{m: float(np.mean([r["all"][m] for r in rs])) for m in MEASURES},
                                          **{m + "_sd": float(np.std([r["all"][m] for r in rs])) for m in MEASURES}}
    def grp(fn):
        return [r for r in ok.values() if fn(r)]
    contrasts = {
        "HB_2v3": (lambda r: r["hand"] == "2" and cells["herbal_B"](r), lambda r: r["hand"] == "3" and cells["herbal_B"](r)),
        "HB_2v5": (lambda r: r["hand"] == "2" and cells["herbal_B"](r), lambda r: r["hand"] == "5" and cells["herbal_B"](r)),
        "HB_3v5": (lambda r: r["hand"] == "3" and cells["herbal_B"](r), lambda r: r["hand"] == "5" and cells["herbal_B"](r)),
        "HAB_1vB": (lambda r: r["hand"] == "1" and r["section"] == "herbal",
                    lambda r: r["hand"] in ("2", "3", "5") and cells["herbal_B"](r)),
        "S3_AvB": (lambda r: r["hand"] == "3" and r["section"] == "stars" and r["cu"] == "A",
                   lambda r: r["hand"] == "3" and r["section"] == "stars" and r["cu"] == "B"),
        "P1_pharma_v_herbA": (lambda r: r["hand"] == "1" and r["section"] == "pharmaceutical",
                              lambda r: r["hand"] == "1" and cells["herbal_A"](r)),
    }
    for k, (fa, fb) in contrasts.items():
        A, B = grp(fa), grp(fb)
        if len(A) < 1 or len(B) < 1:
            continue
        t = {m: mean_diff_perm([r["all"][m] for r in A], [r["all"][m] for r in B]) for m in MEASURES}
        C.holm(t)
        out["tests"][k] = t
        print(k, {m: (round(x["a"], 2), round(x["b"], 2), round(x["p"], 4), round(x["p_holm"], 4)) for m, x in t.items()})
    print("reliability", out["reliability"])
    C.dump("ink.json", out)


if __name__ == "__main__":
    main()
