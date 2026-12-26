# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 100 addendum (dated exploratory, added after the prereg was merged; PREREG100_ADDENDUM_LAVINDE.md):
the papal-curia cipher signs 1363-1379 (data101, Meister 1906: Lavinde 1379 keys, Petrus 1363-64, the 14th-c. H-sign slip)
as SOURCE sets in the derived-script grammar, and Owner's named pairing 'Lavinde 1379 key 3, cipher for y' vs his Voynich crop.
Steps: build | dist <chunk> <n> | named | fit.   Shapes only; the plaintext letter of a cipher sign carries no implication
for any Voynich glyph."""
import importlib.util, json, random, sys
from pathlib import Path
import numpy as np, cv2
import lib100d as D

BASE = D.BASE; CA = BASE / "data101/cipher_alphabets_1379_1450"
UPLOAD = BASE / "results100/derived/owner_upload_mask.png"     # his crop, adaptive threshold, specks < 30 px removed


def _imp(name, f):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / f); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


def items():
    return json.load(open(CA / "index.json"))["items"]


def build():
    its = items(); skel, sets = {}, {}
    def add(gid, svg):
        sk = D.skeleton(D.T.svg_mask(CA / svg, 300))
        if sk is not None and sk.sum() >= 5: skel[gid] = sk; return True
        return False
    pick = sorted(random.Random("100:cipher_pre1450").sample(range(len(its)), 40))
    sets["cipher_pre1450"] = [g for g, i in (("cipher_pre1450|" + its[j]["id"], its[j]) for j in pick) if add(g, i["svg"])]
    k3 = [i for i in its if i["id"].startswith("lavinde1379.k03.")]
    sets["lavinde_k03"] = [g for g, i in (("lavinde_k03|" + i["id"], i) for i in k3) if add(g, i["svg"])]
    man = dict(sets=sets, complexity={g: D.complexity(s) for g, s in skel.items()})
    keys = sorted(skel)
    np.savez_compressed(D.CACHE / "glyphs_extra.npz", keys=np.array(keys), sk=np.packbits(np.stack([skel[k] for k in keys]), axis=-1))
    json.dump(man, open(D.OUT / "sets_extra.json", "w"), indent=0)
    print({k: len(v) for k, v in sets.items()})


def load_extra():
    z = np.load(D.CACHE / "glyphs_extra.npz")
    return {k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))}


def dist(chunk, nch):
    M = _imp("d1052", "1052_distances.py")
    skel, man = M.load(); tg, full, halves = M.targets(skel, man)
    dbF, dbH = D.TargetDB(full), D.TargetDB(halves)
    ex = load_extra(); src = sorted(ex)[chunk::nch]
    Dv = np.empty((len(src), 112, len(tg)), np.float16); Dh = np.empty((len(src), len(halves)), np.float16)
    for i, g in enumerate(src):
        vs = D.variants(ex[g])
        for r, m in enumerate(vs): Dv[i, r] = dbF.dist(m)
        Dh[i] = dbH.dist(vs[0])
    np.savez(D.CACHE / ("dist_x%d.npz" % chunk), targets=np.array(tg), sources=np.array(src), Dv=Dv, Dh=Dh)
    print("done", chunk)


CASES = [dict(name="lavinde_k03_y__owner_crop", source="lavinde1379.k03.pt_y",
              source_note="Meister 1906 p. 171, key 3 (Vat. Arch. Collect. 393, 1379)",
              query="upload", query_note="Owner's uploaded Voynich crop (folio not identified; see report)"),
         dict(name="lavinde_k04_n__at176", source="lavinde1379.k04.pt_n",
              source_note="Meister 1906 p. 172, key 4 (1379); Owner's Symbol Lab equation flips it both ways (= rot180)",
              query="at176", query_note="v2 master @176 (ZL 3 times; RF1b writes @176 where ZL has k)"),
         dict(name="lavinde_k13_z__f1r_04", source="lavinde1379.k13.pt_z",
              source_note="Meister 1906 p. 173, key 13 (1379); a pi shape, Owner flips it vertically (= mirTB)",
              query="f1r_04", query_note="data56 f1r_04, the f1r red V with curled arms (round 35 G6 = @252/@253, paragraph-start marks)"),
         dict(name="lavinde_k03_f__v3h3_x", source="lavinde1379.k03.pt_f",
              source_note="Meister 1906 p. 171, key 3 (1379); Owner flips it vertically (= mirTB)",
              query="v3h3_x", query_note="font v3 Hand 3 master x (results95/font_v3/glyphs/VoynichWorkshop-Hand3/x.svg)")]
def cap_sk():
    tj = json.load(open(D.OUT / "sets_extra_tiers.json")); z = np.load(D.CACHE / "glyphs_extra_tiers.npz")
    sk = {k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))}
    return {g: sk[g] for g in tj["sets"]["cappelli_verified"]}


CAPPELLI = "data101/cappelli_retrace/svg/pXXXI_04.svg"
for q, qn in (("lig_sh", "v2 master sh"), ("lig_ch", "v2 master ch"), ("ee", "v2 e + e side by side (lib99.row_of)")):
    CASES.append(dict(name="cappelli_pXXXI_04__" + q.replace("lig_", ""), source="cappelli pXXXI_04", source_svg=CAPPELLI,
                      source_note="Cappelli 1899/1901 p. XXXI, '= esse' (two e's, each with a hooked stroke above), retraced in data101",
                      query=q, query_note=qn, rank_pool="cappelli"))


def named():
    """pair test per case: D after each of the 112 rules from the cipher sign to the Voynich query; the same min-over-rules
    statistic for 200 complexity-decile-matched null letters (seed 100) and for every cipher sign (rank)."""
    its = {i["id"]: i for i in items()}
    man = json.load(open(D.OUT / "sets.json")); z = np.load(D.CACHE / "glyphs.npz")
    sk = {k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))}
    pool = [g for ids in man["null"].values() for g in ids]; cx = np.array([man["complexity"][g] for g in pool])
    edges = np.quantile(cx, np.linspace(0, 1, 11)[1:-1]); dec = np.searchsorted(edges, cx)
    ext = {m["name"]: m["mask"] for m in D.L92.voynich_masters()}
    csk = {i: D.skeleton(D.T.svg_mask(CA / its[i]["svg"], 300)) for i in its}
    out = {}
    for c in CASES:
        if c["query"] == "upload": q = cv2.imread(str(UPLOAD), 0) < 128
        elif c["query"] == "f1r_04": q = D.T.svg_mask(BASE / "data56/objects/svg/f1r_04.svg", 1000)
        elif c["query"] == "ee": q = D.L99.row_of(["e", "e"], gap_of="e")
        elif c["query"] == "v3h3_x": q = D.T.svg_mask(BASE / "results95/font_v3/glyphs/VoynichWorkshop-Hand3/x.svg", 1000)
        else: q = ext[c["query"]]
        db = D.TargetDB([D.pen(D.skeleton(q))])
        def allr(s): return np.array([db.dist(v)[0] for v in D.variants(s)])
        ssk = D.skeleton(D.T.svg_mask(BASE / c["source_svg"], 300)) if "source_svg" in c else csk[c["source"]]
        dy = allr(ssk); order = np.argsort(dy)
        td = int(np.searchsorted(edges, D.complexity(ssk)))
        same = np.flatnonzero(dec == td); pick = np.random.default_rng(100).choice(same, min(200, len(same)), replace=False)
        nullmins = np.array([allr(sk[pool[i]]).min() for i in pick])
        rp = csk if c.get("rank_pool", "cipher") == "cipher" else cap_sk()
        ciph = {i: allr(s).min() for i, s in rp.items() if s is not None}
        out[c["name"]] = dict(source=c["source"] + " (" + c["source_note"] + ")", query=c["query_note"],
            identity_D=float(dy[0]), rot180_none_D=float(dy[D.RULES.index("rot180|none")]), mirTB_none_D=float(dy[D.RULES.index("mirTB|none")]),
            best_rule=D.RULES[int(order[0])], best_D=float(dy[order[0]]),
            top5=[(D.RULES[int(j)], float(dy[j])) for j in order[:5]],
            null_letters=dict(n=int(len(pick)), decile=td, mean=float(nullmins.mean()), sd=float(nullmins.std()),
                              p=float((1 + (nullmins <= dy.min()).sum()) / (len(pick) + 1))),
            rank_among_cipher_signs=int(1 + sum(v < dy.min() for v in ciph.values())), n_cipher=len(ciph), rank_pool=c.get("rank_pool", "cipher"),
            nearest_cipher_signs=sorted(((float(v), k) for k, v in ciph.items()))[:5])
        print(c["name"], json.dumps(out[c["name"]], indent=1), flush=True)
    # random pairs: a random cipher sign (seed 100) against a random v2 core master, same min-over-rules D
    core = [m for m in D.L99.masters()[0] if m["name"] != "qo"]; rng = np.random.default_rng(100); rnd = []
    cids = [i for i, s in csk.items() if s is not None]
    for _ in range(200):
        ci = cids[int(rng.integers(len(cids)))]; vm = core[int(rng.integers(len(core)))]
        db = D.TargetDB([D.pen(D.skeleton(vm["mask"]))]); rnd.append(min(db.dist(v)[0] for v in D.variants(csk[ci])))
    rnd = np.array(rnd)
    for k, r in out.items():
        r["random_pairs"] = dict(n=200, mean=float(rnd.mean()), sd=float(rnd.std()), percentile_of_this_pair=float((rnd < r["best_D"]).mean() * 100))
    out["_random_pairs_note"] = "200 random (cipher sign, v2 core master) pairs, min over the 112 rules; a pair's percentile = share of random pairs closer"
    json.dump(out, open(D.OUT / "lavinde_named.json", "w"), indent=1)


GALLOWS = ["k", "t", "p", "f", "lig_cth", "lig_ckh", "lig_cph", "lig_cfh"]


def gallows_family(F, data, s, pool, b=1000):
    """does the set map onto the gallows / k family more than null pseudo-scripts do?  Per target: min over sources and
    variant rules of D (k-size subsets as in the set test); statistic = mean over the 8 gallows targets minus mean over
    the other 19 (negative = gallows relatively closer).  Null: pooled complexity-matched pseudo-scripts."""
    G = data.group("voy"); tg = [t.split("|")[1] for t in data.man["targets"]["voy"]]
    gi = np.array([t in GALLOWS for t in tg])
    def stat(ids):
        m = G["Dv"][F.six(data, ids)].min((0, 1)); return float(m[gi].mean() - m[~gi].mean()), float(m[gi].mean())
    subs = F.subsets(data.man["sets"][s]); obs = np.mean([stat(x) for x in subs], 0)
    rng = np.random.default_rng(107)
    null = np.array([np.mean([stat(pool.pseudo(x, rng)) for x in subs], 0) for _ in range(b)])
    return dict(obs_contrast=obs[0], obs_gallows_meanD=obs[1], null_contrast_mean=float(null[:, 0].mean()), null_contrast_sd=float(null[:, 0].std()),
                p_contrast=float((1 + (null[:, 0] <= obs[0]).sum()) / (b + 1)),
                null_gallows_meanD=float(null[:, 1].mean()), p_gallows_meanD=float((1 + (null[:, 1] <= obs[1]).sum()) / (b + 1)))


def fit():
    """the set-level fits of cipher_pre1450 / lavinde_k03 run inside 1053_fit.py (EXTRA); here only the gallows-family test."""
    F = _imp("f1053", "1053_fit.py")
    data = F.Data(extra=True); pool = F.Pool(data); out = {}
    for s in ("cipher_pre1450", "lavinde_k03") + tuple(F.PRIMARY):
        out[s] = gallows_family(F, data, s, pool); print(s, out[s], flush=True)
    F.jdump(out, D.OUT / "gallows_family.json")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "build": build()
    elif a == "dist": dist(int(sys.argv[2]), int(sys.argv[3]))
    elif a == "named": named()
    elif a == "fit": fit()
