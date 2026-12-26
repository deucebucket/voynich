"""Round 100 addendum 2 (dated exploratory; PREREG100_ADDENDUM_DATE_GRADIENT.md): MDL excess gain per dated tier of the
same sign families (Greek 10th-11th c., Greek 1478, Latin 1350-1450 / 1450-1550 if merged, Unicode 1620-1720 tables),
against the Voynich targets and, as controls, Latin minuscule, five null scripts and Cherokee.
Steps: build | latdist <chunk> <n> | tierdist <chunk> <n> | run <chunk> <n> | merge.   Shapes only; a gradient is not a date."""
import importlib.util, json, random, sys
from pathlib import Path
import numpy as np
import lib100d as D

BASE = D.BASE; CAP = 40; NBOOT, NNULL = 100, 20


def _imp(name, f):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / f); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


def tier_items():
    """-> {tier: [(name, mask)]} for tiers whose data is present."""
    out = {}
    g101 = BASE / "data101/greek_alchemical_signs/index.json"
    if g101.exists():
        idx = json.load(open(g101.parent / "symbollab_set.json"))["items"]          # dated signs only (later second signs have no date)
        out["a_greek_10_11c"] = [(i["id"], D.T.svg_mask(g101.parent / i["svg_path"], 300)) for i in idx if i.get("date_start") and i["date_end"] < 1450]
        out["_a_source"] = "data101/greek_alchemical_signs"
    bj = BASE / "data101/bastarda_ljs174/symbollab_set.json"
    if bj.exists():
        out["bastarda_ljs174"] = [(i["id"], D.T.svg_mask(bj.parent / i["svg_path"], 300)) for i in json.load(open(bj))["items"]]
    cv = BASE / "data101/verification/cappelli_verify.json"; rt = BASE / "data101/cappelli_retrace/svg"
    if cv.exists():
        res = []
        for i in json.load(open(cv))["items"]:
            sid = i["id"].split(".")[-1]
            if not i["gloss_verified"]: continue
            if (rt / (sid + ".svg")).exists(): res.append((sid + " (retraced)", D.T.svg_mask(rt / (sid + ".svg"), 300)))
            elif i["trace_ok"]: res.append((sid, D.T.svg_mask(BASE / "data45/cappelli_abbrev_signs/svg" / (sid + ".svg"), 300)))
        out["cappelli_verified"] = res
    a = BASE / "data101/astro_signs_latin_1350_1550/index.json"
    if a.exists():
        idx = json.load(open(a))["items"]
        out["b_astro_1350_1450"] = [(i["id"], D.T.svg_mask(a.parent / "svg" / (i["id"] + ".svg"), 300)) for i in idx if i["date_end"] < 1450]
        out["c_astro_1450_1550"] = [(i["id"], D.T.svg_mask(a.parent / "svg" / (i["id"] + ".svg"), 300)) for i in idx if i["date_start"] >= 1450 and i["date_end"] <= 1550]
    return out


def build():
    """skeletons of the tiers that are not already sets; tier membership (existing sets reused where they are the tier)."""
    man = json.load(open(D.OUT / "sets.json")); skel, sets = {}, {}
    ti = tier_items()
    for t, items in ti.items():
        if t.startswith("_"): continue
        if len(items) > CAP: items = [items[i] for i in sorted(random.Random("100:" + t).sample(range(len(items)), CAP))]
        ids = []
        for n, m in items:
            sk = D.skeleton(m)
            if sk is not None and sk.sum() >= 5: skel["%s|%s" % (t, n)] = sk; ids.append("%s|%s" % (t, n))
        sets[t] = ids
    tiers = {}
    tiers["a_greek_10_11c"] = sets.get("a_greek_10_11c") or man["sets"]["alch_pre"]
    tiers["a2_greek_1478"] = man["sets"]["alch_later"]
    for tk in ("b_astro_1350_1450", "c_astro_1450_1550"):
        if tk in sets: tiers[tk] = sets[tk]
    if "bastarda_ljs174" in sets: tiers["b2_bastarda_letters_1401_1404"] = sets["bastarda_ljs174"]   # letters, not signs: separate row
    d = man["sets"]["alch_uni"] + man["sets"]["planet_apoth"]
    tiers["d_unicode_1620_1720"] = [d[i] for i in sorted(random.Random("100:tier_d").sample(range(len(d)), CAP))]
    json.dump(dict(sets=sets, complexity={g: D.complexity(s) for g, s in skel.items()}, tiers=tiers,
                   a_source=ti.get("_a_source", "data99 Dpre (Marc. gr. 299), data101/greek_alchemical_signs not merged"),
                   not_available=[t for t in ("b_astro_1350_1450", "c_astro_1450_1550") if t not in tiers]),
              open(D.OUT / "sets_extra_tiers.json", "w"), indent=0)
    if skel:
        keys = sorted(skel)
        np.savez_compressed(D.CACHE / "glyphs_extra_tiers.npz", keys=np.array(keys), sk=np.packbits(np.stack([skel[k] for k in keys]), axis=-1))
    print({k: len(v) for k, v in tiers.items()})


def all_skel():
    out = {}
    for f in ("glyphs.npz", "glyphs_extra.npz", "glyphs_extra_tiers.npz"):
        p = D.CACHE / f
        if p.exists():
            z = np.load(p); out.update({k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))})
    return out


def lat_targets():
    fp = D.S.font_for("NotoSans-Regular.ttf")
    full = [D.pen(D.skeleton(D.S.to_mask(D.S.render_char(c, fp)))) for c in "abcdefghijklmnopqrstuvwxyz"]
    return full, [h for m in full for h in D.cut_halves(m)]


def latdist(chunk, nch, new_only=False):
    """every source glyph (sets, null pool, addendum sets, tiers) vs the Latin-minuscule target inventory.
    new_only: only glyphs not yet in any distlat file (written as distlat_new<chunk>.npz)."""
    sk = all_skel(); man = json.load(open(D.OUT / "sets.json"))
    full, halves = lat_targets(); dbF, dbH = D.TargetDB(full), D.TargetDB(halves)
    done = set(s for f in D.CACHE.glob("distlat_*.npz") for s in np.load(f)["sources"]) if new_only else set()
    src = sorted(g for g in sk if not g.startswith(("voy|", "scr", "pc1_", "cherokee|", "tgt_")) and g not in done)[chunk::nch]
    Dv = np.empty((len(src), 112, 26), np.float16); Dh = np.empty((len(src), 52), np.float16)
    for i, g in enumerate(src):
        vs = D.variants(sk[g])
        for r, m in enumerate(vs): Dv[i, r] = dbF.dist(m)
        Dh[i] = dbH.dist(vs[0])
        if i % 100 == 0: print(chunk, i, len(src), flush=True)
    np.savez(D.CACHE / (("distlat_new%d.npz" if new_only else "distlat_%d.npz") % chunk), sources=np.array(src), Dv=Dv, Dh=Dh,
             DpY=dbH.dist(D.part_mask("Y")).astype(np.float16), DpX=dbH.dist(D.part_mask("X")).astype(np.float16))
    print("done", chunk)


def tierdist(chunk, nch):
    """new tier glyphs vs the original target inventories (as 1052)."""
    p = D.CACHE / "glyphs_extra_tiers.npz"
    if not p.exists(): print("no new tier glyphs"); return
    M = _imp("d1052", "1052_distances.py"); skel, man = M.load(); tg, full, halves = M.targets(skel, man)
    dbF, dbH = D.TargetDB(full), D.TargetDB(halves)
    z = np.load(p); ex = {k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))}
    src = sorted(ex)[chunk::nch]
    Dv = np.empty((len(src), 112, len(tg)), np.float16); Dh = np.empty((len(src), len(halves)), np.float16)
    for i, g in enumerate(src):
        vs = D.variants(ex[g])
        for r, m in enumerate(vs): Dv[i, r] = dbF.dist(m)
        Dh[i] = dbH.dist(vs[0])
    np.savez(D.CACHE / ("dist_xt%d.npz" % chunk), targets=np.array(tg), sources=np.array(src), Dv=Dv, Dh=Dh)


def load(F):
    data = F.Data(extra=True)
    tj = json.load(open(D.OUT / "sets_extra_tiers.json")); data.man["sets"].update(tj["sets"]); data.cx.update(tj["complexity"])
    # Latin-minuscule target group
    parts = [np.load(f) for f in sorted(D.CACHE.glob("distlat_*.npz"))]
    if not parts: return data, tj
    src = [s for p in parts for s in p["sources"]]; order = np.array([src.index(s) if s in src else -1 for s in data.six])
    Dv = np.concatenate([p["Dv"] for p in parts]).astype(np.float32); Dh = np.concatenate([p["Dh"] for p in parts]).astype(np.float32)
    inv = {s: i for i, s in enumerate(src)}; n = len(data.six); idx = np.empty(n, int)
    for s, i in data.six.items(): idx[i] = inv[s]
    data.groups["lat"] = dict(Dv=Dv[idx], DL=Dh[idx][:, 0::2], DR=Dh[idx][:, 1::2],
                              DpY=np.stack([parts[0]["DpY"][0::2], parts[0]["DpY"][1::2]]).astype(np.float32),
                              DpX=np.stack([parts[0]["DpX"][0::2], parts[0]["DpX"][1::2]]).astype(np.float32), n=26)
    return data, tj


def resampled(data, g, t):
    G = data.group(g)
    return dict(Dv=G["Dv"][:, :, t], DL=G["DL"][:, t], DR=G["DR"][:, t], DpY=G["DpY"][:, t], DpX=G["DpX"][:, t], n=len(t))


def run(chunk, nch):
    F = _imp("f1053", "1053_fit.py"); data, tj = load(F)
    targets = ["voy", "lat", "tgt_ethiopic", "tgt_thai", "tgt_tamil", "tgt_georgian", "tgt_armenian", "cherokee"]
    excl = {"tgt_ethiopic": "ethiopic", "tgt_thai": "thai", "tgt_tamil": "tamil", "tgt_georgian": "georgian", "tgt_armenian": "armenian", "cherokee": "cherokee"}
    jobs = [(g, t) for g in targets for t in tj["tiers"]]
    out = {}
    for j, (g, t) in enumerate(jobs):
        if j % nch != chunk: continue
        pool = F.Pool(data, exclude=(excl[g],) if g in excl else ())
        ids = tj["tiers"][t]; subs = F.subsets(ids)
        obs = float(np.mean([F.gain(data, g, F.six(data, s))[0] for s in subs]))
        rng = np.random.default_rng(100)
        nulls = [[pool.pseudo(s, rng) for s in subs] for _ in range(200)]
        null = np.array([np.mean([F.gain(data, g, F.six(data, s))[0] for s in rep]) for rep in nulls])
        n = data.group(g)["n"]; brng = np.random.default_rng(200); ex = []
        for b in range(NBOOT if g in ("voy", "lat") else 0):
            tt = brng.integers(0, n, n); key = "%s#boot" % g; data.groups[key] = resampled(data, g, tt)
            o = np.mean([F.gain(data, key, F.six(data, s))[0] for s in subs])
            nb = np.mean([np.mean([F.gain(data, key, F.six(data, s))[0] for s in rep]) for rep in nulls[:NNULL]])
            ex.append(o - nb)
        data.groups.pop("%s#boot" % g, None)
        out["%s|%s" % (g, t)] = dict(target=g, tier=t, k=len(subs[0]), n_subsets=len(subs), obs=obs, null_mean=float(null.mean()),
                                     null_sd=float(null.std()), excess=obs - float(null.mean()), z=(obs - null.mean()) / (null.std() + 1e-9),
                                     p=float((1 + (null >= obs).sum()) / 201), ci95=[float(np.percentile(ex, 2.5)), float(np.percentile(ex, 97.5))] if ex else None)
        print(chunk, g, t, round(out["%s|%s" % (g, t)]["excess"], 1), out["%s|%s" % (g, t)]["ci95"], flush=True)
        F.jdump(out, D.CACHE / ("grad_part%d.json" % chunk))


def settest(name):
    """full set-level test (as 1053 for a primary set) for a set that landed after the main run, e.g. bastarda_ljs174."""
    F = _imp("f1053", "1053_fit.py"); data, tj = load(F); pool = F.Pool(data); ids = data.man["sets"][name]
    r = F.test(data, "voy", ids, pool); r["describe"] = F.describe(data, "voy", ids)
    r["scrambled"] = {"scr%d" % sd: float(np.mean([F.gain(data, "scr%d" % sd, F.six(data, x))[0] for x in F.subsets(ids)])) for sd in range(1, 6)}
    F.jdump({"set|" + name: r}, D.OUT / ("fit_extra_%s.json" % name)); print(name, r["obs"][0], r["p"][0], r["coherent_rank"])


def merge(nch):
    out = {}
    for c in range(nch): out.update(json.load(open(D.CACHE / ("grad_part%d.json" % c))))
    tj = json.load(open(D.OUT / "sets_extra_tiers.json"))
    json.dump(dict(results=out, tiers={k: len(v) for k, v in tj["tiers"].items()}, a_source=tj["a_source"],
                   not_available=tj["not_available"], labels={"d_unicode_1620_1720": "post-period form (1620-1720 tables)"}),
              open(D.OUT / "date_gradient.json", "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "build": build()
    elif a == "latdist": latdist(int(sys.argv[2]), int(sys.argv[3]))
    elif a == "latdist_new": latdist(int(sys.argv[2]), int(sys.argv[3]), new_only=True)
    elif a == "tierdist": tierdist(int(sys.argv[2]), int(sys.argv[3]))
    elif a == "run": run(int(sys.argv[2]), int(sys.argv[3]))
    elif a == "merge": merge(int(sys.argv[2]))
    elif a == "settest": settest(sys.argv[2])
