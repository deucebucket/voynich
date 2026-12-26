#!/usr/bin/env python3
"""Round 63 main run (prereg sections 2-5).  Writes results63/genre63.json and
results63/column63.json.  About 10-20 minutes on 14 processes."""
import json, random, sys, time, collections, pathlib
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib63 as G  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

N_NULL = 30
N_PSEUDO = 1000
NPROC = 14
MAIN_CELLS = ["herbal_A", "herbal_B", "biological", "stars", "pharmaceutical", "text_only"]
EXTRA_CELLS = ["cosmo_astro", "whole"]


def _feat(args):
    lines, seed = args
    return G.features(lines, seed)


def feats(pool, blocks, seed0):
    return np.array(pool.map(_feat, [(b, seed0 + i) for i, b in enumerate(blocks)], chunksize=4)) if blocks else np.zeros((0, len(G.FEATURES)))


def to_tok(words):
    return [(w, w[-1]) for w in words]


def sim_catalogue(vtoks, seed, frac=1.0):
    """Prereg G2: simulated catalogue on the voynich_running skeleton."""
    rng = random.Random(seed)
    cnt = collections.Counter(t["w"] for t in vtoks)
    heads = sorted(w for w, n in cnt.items() if 2 <= n <= 20)
    qty_pool = sorted(w for w, n in cnt.items() if n >= 20)
    unit_pool = sorted(w for w, n in cnt.items() if n >= 5 and w[-1] in "mg")
    qty = rng.sample(qty_pool, 8)
    unit = rng.sample(unit_pool, 4)
    zq = np.array([1 / (i + 1) for i in range(8)]); zq /= zq.sum()
    zu = np.array([1 / (i + 1) for i in range(4)]); zu /= zu.sum()
    uni = [t["w"] for t in vtoks]
    nrng = np.random.default_rng(seed)
    lines = G.lines_from_tokens(vtoks)
    out = []
    for _, _, cell, toks in lines:
        n = len(toks)
        head = rng.choice(heads)
        if rng.random() >= frac:
            ws = [head] + [rng.choice(uni) for _ in range(n - 1)]
        elif n == 1:
            ws = [head]
        elif n == 2:
            ws = [head, unit[nrng.choice(4, p=zu)]]
        else:
            ws = [head] + [rng.choice(uni) for _ in range(n - 3)] + [qty[nrng.choice(8, p=zq)], unit[nrng.choice(4, p=zu)]]
        out.append([(w, G.L.tokenize(w, version="10b")[-1]) for w in ws])
    return out, {"qty": qty, "unit": unit}


def encrypt_units(units, seed=1):
    rng = random.Random(seed)
    letters = "abcdefghijklmnopqrstuvwxyz"
    perm = list(letters)
    rng.shuffle(perm)
    key = dict(zip(letters, perm))
    return [["".join(key.get(c, c) for c in w) for w in u] for u in units]


def balanced_acc(y, yhat, k):
    return float(np.mean([np.mean(yhat[y == c] == c) for c in range(k) if np.any(y == c)]))


def main():
    t0 = time.time()
    data = json.loads((G.BASE / "data63" / "units63.json").read_text())
    wpl = G.wpl_distribution()
    docs = [d for d in data["docs"] if d["class"] != "extra"]
    extras = [d for d in data["docs"] if d["class"] == "extra"]
    pool = Pool(NPROC)

    # ---------------- control documents
    doc_lines, doc_blocks = {}, {}
    for i, d in enumerate(docs):
        lines = G.wrap_units([to_tok(u["t"]) for u in d["units"]], wpl, 6301 + i)
        doc_lines[d["id"]] = lines
        doc_blocks[d["id"]] = G.blocks_of(lines)
    X, y4, grp = [], [], []
    for i, d in enumerate(docs):
        F = feats(pool, doc_blocks[d["id"]], 630000 + 1000 * i)
        X.append(F); y4 += [G.CLASSES.index(d["class"])] * len(F); grp += [d["id"]] * len(F)
        print(f"{d['id']:24s} lines {len(doc_lines[d['id']]):5d} blocks {len(F):3d}  {time.time()-t0:.0f}s", flush=True)
    X = np.vstack(X); y4 = np.array(y4); grp = np.array(grp)
    y2 = (y4 == 0).astype(int)  # 1 = list ... use class index 1 for list in binary
    yb = 1 - y2  # binary labels: 0 = list, 1 = other  (so P[:,0] = P(list))

    # ---------------- leave one document out
    p_list_lodo = np.zeros(len(X)); p4_lodo = np.zeros((len(X), 4))
    for d in docs:
        te = grp == d["id"]
        if not te.any():
            continue
        m2 = G.Logit().fit(X[~te], yb[~te], 2)
        m4 = G.Logit().fit(X[~te], y4[~te], 4)
        p_list_lodo[te] = m2.predict_proba(X[te])[:, 0]
        p4_lodo[te] = m4.predict_proba(X[te])
    pred2 = (p_list_lodo > 0.5).astype(int)
    bacc2 = balanced_acc(y2, pred2, 2)
    pred4 = p4_lodo.argmax(1)
    bacc4 = balanced_acc(y4, pred4, 4)
    conf4 = [[int(np.sum((y4 == a) & (pred4 == b))) for b in range(4)] for a in range(4)]
    per_doc = {}
    for d in docs:
        te = grp == d["id"]
        per_doc[d["id"]] = {"class": d["class"], "blocks": int(te.sum()),
                            "mean_p_list": float(p_list_lodo[te].mean()) if te.any() else None,
                            "share_blocks_list": float(np.mean(p_list_lodo[te] > 0.5)) if te.any() else None,
                            "mean_p4": p4_lodo[te].mean(0).round(3).tolist() if te.any() else None}
    n_list_fail = sum(1 for d in docs if d["class"] == "list" and per_doc[d["id"]]["mean_p_list"] is not None and per_doc[d["id"]]["mean_p_list"] <= 0.5)
    G1 = bacc2 >= 0.80 and n_list_fail <= 1
    print(f"LODO binary bacc {bacc2:.3f}, 4-class bacc {bacc4:.3f}, list docs failing {n_list_fail}, G1 {G1}", flush=True)

    # ---------------- final models
    M2 = G.Logit().fit(X, yb, 2)
    M4 = G.Logit().fit(X, y4, 4)
    Z = (X - M2.mu) / M2.sd
    centroids = {c: Z[y4 == k].mean(0) for k, c in enumerate(G.CLASSES)}
    coef = dict(zip(G.FEATURES, (-M2.W[:, 0] + M2.W[:, 1]).round(3).tolist()))  # positive = towards OTHER
    coef_list = {k: -v for k, v in coef.items()}

    def place(F):
        if len(F) == 0:
            return None
        P2 = M2.predict_proba(F)[:, 0]
        P4 = M4.predict_proba(F)
        zf = (F.mean(0) - M2.mu) / M2.sd
        dist = {c: float(np.linalg.norm(zf - centroids[c])) for c in G.CLASSES}
        return {"blocks": len(F), "mean_p_list": float(P2.mean()), "share_blocks_list": float(np.mean(P2 > 0.5)),
                "p_list_blocks": P2.round(3).tolist(), "mean_p4": dict(zip(G.CLASSES, P4.mean(0).round(3).tolist())),
                "argmax4": G.CLASSES[int(P4.mean(0).argmax())], "nearest_centroid": min(dist, key=dist.get),
                "centroid_dist": {k: round(v, 3) for k, v in dist.items()}, "mean_features": dict(zip(G.FEATURES, F.mean(0).round(4).tolist()))}

    # ---------------- controls not in training
    vt = G.voynich_tokens()
    sim_lines, sim_info = sim_catalogue(vt, 6302, 1.0)
    simw_lines, _ = sim_catalogue(vt, 6302, 0.5)
    timm = timm_tokens(vt, 63)
    timm_lines = [l[3] for l in G.lines_from_tokens(timm)]
    bede_i = [i for i, d in enumerate(docs) if d["id"] == "bede"][0]
    enc_units = encrypt_units([u["t"] for u in docs[bede_i]["units"]])
    enc_lines = G.wrap_units([to_tok(u) for u in enc_units], wpl, 6301 + bede_i)
    others = {"sim_catalogue": sim_lines, "sim_catalogue_50pct": simw_lines, "timm": timm_lines, "encrypted_bede": enc_lines}
    for j, d in enumerate(extras):
        others[d["id"]] = G.wrap_units([to_tok(u["t"]) for u in d["units"]], wpl, 6390 + j)
    ctl_place = {}
    for j, (name, lines) in enumerate(others.items()):
        F = feats(pool, G.blocks_of(lines[:G.MAX_LINES] if name in ("litany_all", "psalms") else lines), 640000 + 10000 * j)
        ctl_place[name] = place(F)
        print(f"{name:22s} mean P(list) {ctl_place[name]['mean_p_list']:.3f} share {ctl_place[name]['share_blocks_list']:.2f} argmax {ctl_place[name]['argmax4']}", flush=True)
    G2 = ctl_place["sim_catalogue"]["share_blocks_list"] >= 0.80
    timm_list = ctl_place["timm"]["mean_p_list"] >= 0.5

    # ---------------- Voynich
    vlines = G.lines_from_tokens(vt)
    def cell_lines(vl, cell):
        return [l[3] for l in vl if cell == "whole" or l[2] == cell]
    vplace, pseudo = {}, {}
    for j, cell in enumerate(MAIN_CELLS + EXTRA_CELLS):
        cl = cell_lines(vlines, cell)
        F = feats(pool, G.blocks_of(cl), 700000 + 10000 * j)
        vplace[cell] = place(F) or {"blocks": 0}
        vplace[cell]["lines"] = len(cl)
        # pseudo-blocks
        rng = random.Random(6303 + j)
        pbs = []
        for _ in range(N_PSEUDO):
            s = rng.randrange(len(cl))
            pbs.append([cl[(s + k) % len(cl)] for k in range(min(G.BLOCK, len(cl)))])
        PF = feats(pool, pbs, 800000 + 10000 * j)
        P2 = M2.predict_proba(PF)[:, 0]
        P4 = M4.predict_proba(PF)
        pseudo[cell] = {"mean": float(P2.mean()), "lo90": float(np.percentile(P2, 5)), "hi90": float(np.percentile(P2, 95)),
                        "mean_p4": dict(zip(G.CLASSES, P4.mean(0).round(3).tolist())),
                        "argmax4": G.CLASSES[int(P4.mean(0).argmax())]}
        print(f"VOYNICH {cell:15s} lines {len(cl):5d} blocks {vplace[cell]['blocks']:2d} P(list) {vplace[cell].get('mean_p_list', float('nan')):.3f} pseudo {P2.mean():.3f} [{pseudo[cell]['lo90']:.3f},{pseudo[cell]['hi90']:.3f}] argmax {pseudo[cell]['argmax4']}  {time.time()-t0:.0f}s", flush=True)

    # ---------------- shuffled-Voynich null
    null = {c: [] for c in MAIN_CELLS + EXTRA_CELLS}
    null4 = {c: [] for c in MAIN_CELLS + EXTRA_CELLS}
    for s in range(N_NULL):
        sh = G.lines_from_tokens(G.shuffle_within_page(vt, 6310 + s))
        for j, cell in enumerate(MAIN_CELLS + EXTRA_CELLS):
            F = feats(pool, G.blocks_of(cell_lines(sh, cell)), 900000 + 100000 * s + 1000 * j)
            if len(F):
                null[cell].append(float(M2.predict_proba(F)[:, 0].mean()))
                null4[cell].append(M4.predict_proba(F).mean(0).tolist())
        print(f"null seed {s} done {time.time()-t0:.0f}s", flush=True)
    verdict = {}
    for cell in MAIN_CELLS + EXTRA_CELLS:
        v = vplace[cell]
        if not null[cell]:
            continue
        mu, sd = float(np.mean(null[cell])), float(np.std(null[cell], ddof=1))
        z = (v["mean_p_list"] - mu) / sd if sd > 0 else float("nan")
        v["null"] = {"mean": mu, "sd": sd, "z": z, "ratio": v["mean_p_list"] / mu if mu > 0 else None,
                     "mean_p4": dict(zip(G.CLASSES, np.mean(null4[cell], 0).round(3).tolist()))}
        ps = pseudo[cell]
        if ps["mean"] > 0.5 and ps["lo90"] > 0.5 and z >= 3 and ps["argmax4"] == "list":
            verdict[cell] = "catalogue-like"
        elif ps["mean"] < 0.5 and ps["hi90"] < 0.5:
            verdict[cell] = "not catalogue-like"
        else:
            verdict[cell] = "undetermined"
    n_cat = sum(verdict[c] == "catalogue-like" for c in MAIN_CELLS)
    if not (G1 and G2):
        overall = "uninformative (gate failed)"
    elif n_cat >= 4:
        overall = "supported" + (" (not specific: Timm classified list)" if timm_list else "")
    elif n_cat >= 1:
        overall = "partial" + (" (not specific: Timm classified list)" if timm_list else "")
    else:
        overall = "not supported"
    print("verdicts", verdict, overall, flush=True)

    out = {"features": G.FEATURES, "classes": G.CLASSES,
           "lodo": {"binary_balanced_acc": bacc2, "fourclass_balanced_acc": bacc4, "confusion4": conf4,
                    "list_docs_failing": n_list_fail, "per_doc": per_doc},
           "gates": {"G1": G1, "G2": G2, "timm_classified_list": timm_list},
           "coef_towards_list": coef_list, "sim_info": sim_info, "controls_out_of_training": ctl_place,
           "voynich": vplace, "pseudo": pseudo, "null_raw": null, "verdict_per_cell": verdict,
           "n_catalogue_like_main": n_cat, "overall": overall,
           "doc_lines": {k: len(v) for k, v in doc_lines.items()}}
    (G.RES / "genre63.json").write_text(json.dumps(out, indent=1))

    # ---------------- column analysis (prereg section 5)
    col = {"docs": {}, "voynich": {}, "controls": {}}
    for d in docs:
        col["docs"][d["id"]] = dict(G.column_stats(doc_lines[d["id"]]), cls=d["class"])
    mg = lambda w, u: u in ("m", "g")  # noqa: E731
    for cell in MAIN_CELLS + EXTRA_CELLS:
        cl = cell_lines(vlines, cell)
        col["voynich"][cell] = {"column_types": G.column_stats(cl), "mg": G.column_stats(cl, mg)}
    for name in ("sim_catalogue", "timm", "encrypted_bede"):
        col["controls"][name] = {"column_types": G.column_stats(others[name]), "mg": G.column_stats(others[name], mg)}
    nullc = {c: {"C1": [], "C3": []} for c in MAIN_CELLS + EXTRA_CELLS}
    for s in range(N_NULL):
        sh = G.lines_from_tokens(G.shuffle_within_page(vt, 6310 + s))
        for cell in MAIN_CELLS + EXTRA_CELLS:
            st = G.column_stats(cell_lines(sh, cell), mg)
            nullc[cell]["C1"].append(st["C1_coverage"]); nullc[cell]["C3"].append(st["C3_exclusivity"])
    for cell in nullc:
        for k, key in (("C1", "C1_coverage"), ("C3", "C3_exclusivity")):
            a = np.array(nullc[cell][k]); o = col["voynich"][cell]["mg"][key]
            col["voynich"][cell]["mg"][f"null_{k}"] = {"mean": float(a.mean()), "sd": float(a.std(ddof=1)),
                                                      "z": float((o - a.mean()) / a.std(ddof=1)), "ratio": float(o / a.mean())}
    # rule
    keys = ["C1_coverage", "C2_closure", "C3_exclusivity", "C5_penult_closure"]
    lst = [col["docs"][d["id"]] for d in docs if d["class"] == "list"]
    rng_ = {k: (min(x[k] for x in lst), max(x[k] for x in lst)) for k in keys}
    def rule(st):
        inside = {k: bool(rng_[k][0] <= st[k] <= rng_[k][1]) if st[k] == st[k] else False for k in keys}
        n = sum(inside.values())
        return {"inside": inside, "n_inside": n, "call": "value-column-like" if n == 4 else ("partly" if n >= 2 else "not")}
    col["list_range"] = rng_
    for cell in col["voynich"]:
        col["voynich"][cell]["mg_rule"] = rule(col["voynich"][cell]["mg"])
        col["voynich"][cell]["coltypes_rule"] = rule(col["voynich"][cell]["column_types"])
    for did in col["docs"]:
        col["docs"][did]["rule"] = rule(col["docs"][did])
    for name in col["controls"]:
        col["controls"][name]["mg_rule"] = rule(col["controls"][name]["mg"])

    # numerals, descriptive (list documents)
    import re
    ROM = re.compile(r"^m{0,3}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$")
    def numval(w):
        if w.isdigit():
            return int(w)
        if w in ("d", "l", "c", "m"):
            return None
        ww = re.sub(r"j$", "i", w)
        if ww and ROM.match(ww):
            v, prev = 0, 0
            for ch in reversed(ww):
                x = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100, "d": 500, "m": 1000}[ch]
                v = v - x if x < prev else v + x
                prev = max(prev, x)
            return v
        return None
    num = {}
    for d in docs:
        if d["class"] != "list":
            continue
        lines = doc_lines[d["id"]]
        vals = [numval(w) for l in lines for w, _ in l]
        vals = [v for v in vals if v]
        cst = col["docs"][d["id"]]
        top = collections.Counter(vals).most_common(10)
        ends = [l[-1][0] for l in lines if len(l) >= 2]
        pen = [l[-2][0] for l in lines if len(l) >= 3]
        num[d["id"]] = {"numeral_tokens": len(vals), "share_top10_values": sum(n for _, n in top) / len(vals) if vals else None,
                        "top_values": top[:6], "numeral_share_line_final": float(np.mean([numval(w) is not None for w in ends])),
                        "numeral_share_penultimate": float(np.mean([numval(w) is not None for w in pen])),
                        "leading_digit_1_share_arabic": float(np.mean([str(v)[0] == "1" for v in vals])) if vals else None}
    col["numerals"] = num
    (G.RES / "column63.json").write_text(json.dumps(col, indent=1, default=lambda o: o if not isinstance(o, np.generic) else o.item()))
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
