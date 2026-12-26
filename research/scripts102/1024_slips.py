#!/usr/bin/env python3
"""Round 102 part C: are rare glyphs and image outliers better explained as slips of a common glyph?

python3 scripts102/1024_slips.py [calibrate] [voynich] [sheet]
  calibrate: tau from real rare letters in Latin (Bede y z k v, Caesar y); recall on injected slips in
             Italian prose and in Voynich
  voynich  : calls for every rare-unit occurrence (10b units, < 20 occurrences) in voynich_all and for the
             part-A outliers / label mismatches; data102/corrections_candidates.json
  sheet    : results102/slips.png
"""
import collections
import json
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402
import lib10 as L  # noqa: E402

OUT = K.RES / "slips.json"
WORK = K.RES / "work"
COMMON_MIN = 100
N_INJ, ROUND = 300, 15
TAUS = [x / 4 for x in range(0, 161)]


def load_out():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def save(key, val):
    o = load_out()
    o[key] = val
    K.dump(OUT, o)


class PageModels:
    """Word models trained on all pages except one (cached per page)."""

    def __init__(self, recs):
        self.recs = recs
        self.cache = {}

    def get(self, page):
        m = self.cache.get(page)
        if m is None:
            tr = [r["u"] for r in self.recs if r["pg"] != page]
            m = K.WordModel(tr)
            m.lexset = collections.Counter(tuple(u) for u in tr)
            self.cache = {page: m}            # keep one (memory)
        return m


def score(model, units, j, candidates):
    s_g = model.logp(units)
    best = []
    for X in candidates:
        w = list(units)
        w[j] = X
        best.append((model.logp(w), X, model.lexset.get(tuple(w), 0)))
    best.sort(reverse=True)
    (s1, x1, a1), (s2, _, _) = best[0], best[1]
    return dict(LR=s1 - s_g, X=x1, margin=s1 - s2, attested=a1, s_g=s_g)


def call(sc, tau):
    if sc["LR"] >= tau and sc["attested"] > 0 and sc["margin"] >= 1:
        return "likely slip"
    if sc["LR"] < 0 or sc["attested"] == 0:
        return "genuine rare sign"
    return "undecided"


def run_instances(recs, inst, candidates):
    """inst: list of (rec index, slot).  Groups by page so one model per page."""
    pm = PageModels(recs)
    out = [None] * len(inst)
    order = sorted(range(len(inst)), key=lambda i: recs[inst[i][0]]["pg"])
    for i in order:
        ri, j = inst[i]
        m = pm.get(recs[ri]["pg"])
        out[i] = score(m, recs[ri]["u"], j, candidates)
    return out


def inject(recs, seed, n, rounds_of):
    """Yield (recs copy, list of (rec index, slot, true unit)) in rounds of `rounds_of` injections, each round
    a fresh copy so the injected symbol stays rare (< 20)."""
    rng = random.Random(seed)
    c = K.unit_counts(recs)
    common = {u for u, v in c.items() if v >= COMMON_MIN}
    pos = [(i, j) for i, r in enumerate(recs) for j, u in enumerate(r["u"]) if u in common]
    picks = rng.sample(pos, n)
    for k in range(0, n, rounds_of):
        cp = [dict(r) for r in recs]
        lst = []
        for i, j in picks[k:k + rounds_of]:
            u = list(cp[i]["u"])
            true = u[j]
            u[j] = "§"
            cp[i] = dict(cp[i], u=u)
            lst.append((i, j, true))
        yield cp, lst


def stage_calibrate():
    res = {}
    # (a) real rare letters
    real = []
    for name, letters in (("latin_bede", ("y", "z", "k", "v")), ("latin_caesar", ("y",))):
        recs = K.control(name)
        c = K.unit_counts(recs)
        cand = sorted(u for u, v in c.items() if v >= COMMON_MIN and u not in letters)
        inst = [(i, j) for i, r in enumerate(recs) for j, u in enumerate(r["u"]) if u in letters]
        scs = run_instances(recs, inst, cand)
        real += [dict(text=name, unit=recs[i]["u"][j], word=recs[i]["w"], **s) for (i, j), s in zip(inst, scs)]
    rates = {t: sum(call(s, t) == "likely slip" for s in real) / len(real) for t in TAUS}
    tau = min([t for t, r in rates.items() if r <= 0.10] or [max(TAUS)])
    res["real_rare"] = dict(n=len(real), false_slip_by_tau={str(k): v for k, v in rates.items() if k % 1 == 0},
                            tau=tau, false_slip_at_tau=rates[tau],
                            calls=collections.Counter(call(s, tau) for s in real),
                            examples=[dict(word=s["word"], unit=s["unit"], X=s["X"], LR=s["LR"], call=call(s, tau))
                                      for s in real[:40]])
    print("tau", tau, "false-slip", rates[tau], flush=True)
    # (b) injected slips
    for name in ("italian_prose", "voynich"):
        if name == "voynich":
            recs = K.voynich("C0")
        else:
            recs = K.control(name)
        c = K.unit_counts(recs)
        cand = sorted(u for u, v in c.items() if v >= COMMON_MIN)
        tot, hit, calls = 0, 0, collections.Counter()
        for cp, lst in inject(recs, 77, N_INJ, ROUND):
            scs = run_instances(cp, [(i, j) for i, j, _ in lst], cand)
            for (i, j, true), s in zip(lst, scs):
                cl = call(s, tau)
                calls[cl] += 1
                tot += 1
                hit += cl == "likely slip" and s["X"] == true
        res["inject_" + name] = dict(n=tot, recall_true_letter=hit / tot, calls=dict(calls))
        print(name, hit / tot, dict(calls), flush=True)
    # base rate: one-edit neighbour density among common-glyph instances in real Voynich words
    recs = K.voynich("C0")
    c = K.unit_counts(recs)
    cand = sorted(u for u, v in c.items() if v >= COMMON_MIN)
    lex = collections.Counter(tuple(r["u"]) for r in recs)
    rng = random.Random(5)
    pos = [(i, j) for i, r in enumerate(recs) for j, u in enumerate(r["u"]) if u in cand]
    samp = rng.sample(pos, 2000)
    dens = 0
    for i, j in samp:
        u = recs[i]["u"]
        dens += any(lex.get(tuple(u[:j] + [x] + u[j + 1:]), 0) > 0 for x in cand if x != u[j])
    res["neighbour_density_voynich"] = dens / len(samp)
    gate = res["real_rare"]["false_slip_at_tau"] <= 0.10 and res["inject_italian_prose"]["recall_true_letter"] >= 0.5 \
        and res["inject_voynich"]["recall_true_letter"] >= 0.5
    res["gate_C_pass"] = bool(gate)
    save("calibration", res)


def r35_crops():
    p = K.first_existing("results35/crops_meta.json")
    meta = json.loads(p.read_text())["records"]
    z = np.load(K.first_existing("results35/crops.npz"), allow_pickle=False)
    ids = list(z["ids"])
    by = collections.defaultdict(list)
    for m in meta:
        by[(m["locus"], m["code"])].append(m)
    return by, ids, z


def stage_voynich():
    cal = load_out()["calibration"]
    tau = cal["real_rare"]["tau"]
    gate = cal["gate_C_pass"]
    run = K.voynich("C0")
    c = K.unit_counts(run)
    rare = {u for u, v in c.items() if v < K.RARE_MIN}
    cand = sorted(u for u, v in c.items() if v >= COMMON_MIN)
    allt = L.load_corpus("voynich_all", version="10b")
    allr = K.word_records(allt, lambda t: K.carve(t["w"], K.B0_MULTI))
    # instances in voynich_all; models trained on running text of other pages, plus the instance's own
    # record scored as is
    pm = PageModels(run)
    by35, ids35, z35 = r35_crops()
    used35 = collections.Counter()
    out = []
    for ri in sorted(range(len(allr)), key=lambda i: allr[i]["pg"]):
        r = allr[ri]
        for j, u in enumerate(r["u"]):
            if u not in rare:
                continue
            m = pm.get(r["pg"])
            s = score(m, r["u"], j, cand)
            locus = r["ln"].replace(":", ".")
            crop = None
            if u.startswith("@"):
                lst = by35.get((locus, u), [])
                k = used35[(locus, u)]
                if k < len(lst):
                    crop = lst[k]["id"]
                used35[(locus, u)] += 1
            out.append(dict(kind="rare_glyph", page=r["pg"], line=r["ln"], word=r["w"], units=r["u"], position=j,
                            glyph=u, glyph_count=c.get(u, 0), proposed=s["X"], LR=s["LR"], margin=s["margin"],
                            attested_count=s["attested"], call=call(s, tau), crop_id=crop,
                            line_type=allt[ri].get("lt")))
    print("rare instances", len(out), collections.Counter(x["call"] for x in out), flush=True)
    # part-A outliers and label mismatches (B1 carving, the round-22 units)
    pa = json.loads((K.RES / "partA_summary.json").read_text())
    meta = json.loads((WORK / "partA_meta.json").read_text())
    run1 = K.voynich("C1")
    pm1 = PageModels(run1)
    img = []
    items = [("outlier", x) for x in pa["outliers"]] + [("label_mismatch", x) for x in pa["mismatch"]]
    items.sort(key=lambda kv: meta[kv[1]["i"]]["page"])
    for kind, x in items:
        mm = meta[x["i"]]
        ctx = mm.get("ctx")
        if not ctx:
            continue
        cands = [y for y in x["near3"] if y != mm["eva"]]
        if not cands:
            continue
        m = pm1.get(mm["page"])
        units = ctx["u"]
        s_g = m.logp(units)
        sc = []
        for Y in cands:
            w = list(units)
            w[ctx["slot"]] = Y
            sc.append((m.logp(w), Y, m.lexset.get(tuple(w), 0)))
        sc.sort(reverse=True)
        s1, y1, a1 = sc[0]
        margin = s1 - sc[1][0] if len(sc) > 1 else 99.0
        s = dict(LR=s1 - s_g, X=y1, margin=margin, attested=a1)
        cl = call(s, tau)
        cl = {"likely slip": "likely mis-transcription or slip", "genuine rare sign": "label consistent with context"}.get(cl, cl)
        img.append(dict(kind=kind, i=x["i"], page=mm["page"], line=mm["line"], box=mm["box"], hand=mm["hand"],
                        word=ctx["w"], units=units, position=ctx["slot"], eva=mm["eva"], shape_nearest=x["near3"],
                        proposed=y1, LR=s["LR"], margin=margin, attested_count=a1, call=cl))
    print("image instances", len(img), collections.Counter((x["kind"], x["call"]) for x in img), flush=True)
    save("voynich", dict(tau=tau, gate_C_pass=gate, rare=out, image=img,
                         counts=dict(rare=dict(collections.Counter(x["call"] for x in out)),
                                     image={f"{k}|{c_}": v for (k, c_), v in
                                            collections.Counter((x["kind"], x["call"]) for x in img).items()})))
    cands = [dict(type="rare_glyph", folio=x["page"], line=x["line"], word=x["word"], position=x["position"],
                  glyph=x["glyph"], proposed=x["proposed"], evidence=dict(LR_bits=round(x["LR"], 2),
                  margin_bits=round(x["margin"], 2), proposed_word_attested_other_pages=x["attested_count"]),
                  crop=f"results102/slips/{x['crop_id'].replace('#', '_')}.png" if x["crop_id"] else None,
                  call=x["call"]) for x in out if x["call"] == "likely slip"]
    cands += [dict(type="image_" + x["kind"], folio=x["page"], line=x["line"], word=x["word"], position=x["position"],
                   glyph=x["eva"], proposed=x["proposed"], box_round22=x["box"],
                   evidence=dict(LR_bits=round(x["LR"], 2), margin_bits=round(x["margin"], 2),
                                 proposed_word_attested_other_pages=x["attested_count"], shape_nearest=x["shape_nearest"]),
                   crop=f"results102/slips/img_{x['i']}.png", call=x["call"]) for x in img
              if x["call"] == "likely mis-transcription or slip"]
    K.dump(K.DATA / "corrections_candidates.json", dict(
        note="Round 102 part C candidates for the transcription-corrections layer. Structural only; the corpus is "
             "not edited. 'likely slip' = the word with the proposed common glyph is attested on other pages and "
             "is >= tau bits more probable under a held-out model than the word as transcribed. Image candidates "
             "come from a noisy round-22 alignment (about 1 crop in 5 mislabelled): many are alignment errors.",
        gate_C_pass=gate, tau_bits=tau, n=len(cands), candidates=cands))


def stage_sheet():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import importlib
    import pickle
    v = load_out()["voynich"]
    by35, ids35, z35 = r35_crops()
    idx35 = {k: i for i, k in enumerate(ids35)}
    (K.RES / "slips").mkdir(parents=True, exist_ok=True)
    A = importlib.import_module("1022_partA_clusters")
    meta = json.loads((WORK / "partA_meta.json").read_text())
    crops = {}
    for name in A.CLASSES:
        for pk, m, fl in pickle.load(open(A.CROPS / f"{name}.pkl", "rb")):
            crops[(m["page"], m["line"], tuple(m["box"]))] = pk
    rare = [x for x in v["rare"] if x["crop_id"]]
    rare.sort(key=lambda x: ({"likely slip": 0, "undecided": 1, "genuine rare sign": 2}[x["call"]], -x["LR"]))
    imgs = [x for x in v["image"] if x["call"] == "likely mis-transcription or slip"]
    imgs.sort(key=lambda x: -x["LR"])
    # every candidate's crop file (referenced by data102/corrections_candidates.json)
    for x in rare:
        if x["call"] == "likely slip" and x["crop_id"] in idx35:
            im = np.asarray(z35["views"][idx35[x["crop_id"]]], float)
            plt.imsave(K.RES / "slips" / (x["crop_id"].replace("#", "_") + ".png"), im / (255.0 if im.max() > 1.5 else 1.0), cmap="gray")
    for x in imgs:
        mm = meta[x["i"]]
        pk = crops.get((mm["page"], mm["line"], tuple(mm["box"])))
        if pk is not None:
            plt.imsave(K.RES / "slips" / f"img_{x['i']}.png", 1 - A.unpack(pk)[60:300, 40:300], cmap="gray", vmin=0, vmax=1)
    rows = [("rare", x) for x in rare[:40]] + [("img", x) for x in imgs[:40]]
    ncol = 8
    nrow = (len(rows) + ncol - 1) // ncol
    fig, axes = plt.subplots(max(nrow, 1), ncol, figsize=(ncol * 2.1, max(nrow, 1) * 2.3))
    axes = np.atleast_2d(axes)
    for ax in axes.ravel():
        ax.axis("off")
    for k, (kind, x) in enumerate(rows):
        ax = axes[k // ncol, k % ncol]
        if kind == "rare":
            im = z35["views"][idx35[x["crop_id"]]] if x["crop_id"] in idx35 else None
            fn = K.RES / "slips" / (x["crop_id"].replace("#", "_") + ".png")
            title = f"{x['line']} {x['glyph']} in {x['word'][:14]}\n{x['call']}"
            if x["call"] != "genuine rare sign":
                title += f": {x['proposed']} ({x['LR']:.1f} b)"
        else:
            mm = meta[x["i"]]
            pk = crops.get((mm["page"], mm["line"], tuple(mm["box"])))
            im = (1 - A.unpack(pk)[60:300, 40:300]) if pk is not None else None
            fn = K.RES / "slips" / f"img_{x['i']}.png"
            title = f"{x['line']} label {x['eva']} in {x['word'][:12]}\nshape+context: {x['proposed']} ({x['LR']:.1f} b)"
        if im is not None:
            im = np.asarray(im, float)
            if im.max() > 1.5:
                im = im / 255.0
            ax.imshow(im, cmap="gray")
            plt.imsave(fn, im, cmap="gray")
        ax.set_title(title, fontsize=5.5)
    fig.suptitle("Round 102 part C: rare-glyph and image-outlier calls (structural; candidates for eye check, not readings)",
                 fontsize=9)
    plt.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(K.RES / "slips.png", dpi=110)
    print("slips sheet", len(rows))


if __name__ == "__main__":
    st = sys.argv[1:] or ["calibrate", "voynich", "sheet"]
    if "calibrate" in st:
        stage_calibrate()
    if "voynich" in st:
        stage_voynich()
    if "sheet" in st:
        stage_sheet()
