#!/usr/bin/env python3
"""Round 78 tests A and B on the Voynich text (prereg scripts78/PREREG78_LAYOUT_REGISTER.md).

    python3 scripts78/783_tests.py      -> results78/tests.json, results78/profiles.json"""
import collections, json
import numpy as np
import lib78 as G

N_PERM = 5000


def profiles(units):
    """pooled rates per layout type (context only, never tested) and per-page table."""
    out = {}
    for lay in G.LAYOUTS:
        us = [u for u in units if u["lay"] == lay]
        ws = [w for u in us for w in u["words"]]; st = [u["words"][0] for u in us]
        ec = collections.Counter(G.end_class(w) for w in ws)
        out[lay] = dict(units=len(us), tokens=len(ws), pages=len({u["pg"] for u in us}),
                        F_o=np.mean([G.f_o(w) for w in ws]), F_otok=np.mean([G.f_otok(w) for w in ws]),
                        F_qo=np.mean([G.f_qo(w) for w in ws]),
                        start_F_o=np.mean([G.f_o(w) for w in st]), start_F_otok=np.mean([G.f_otok(w) for w in st]),
                        start_F_qo=np.mean([G.f_qo(w) for w in st]),
                        end=dict((c, ec[c] / max(len(ws), 1)) for c in G.END_CLASSES))
    return out


def run_A(units, lay, blocks, plan, n_perm=N_PERM, seed0=78000, stats_cache=None):
    res = []
    sc = stats_cache if stats_cache is not None else {}
    for i, (X, feat, pos, bkey) in enumerate(plan):
        if pos not in sc:
            sc[pos] = G.unit_stats(units, pos)
        r = G.paired_test(units, lay, blocks[bkey], X, feat, pos, n_perm=n_perm, seed=seed0 + i, stats=sc[pos])
        r.update(block=bkey)
        res.append(r)
    return res


PRIMARY_A = [(X, f, "TOK", "page") for X in ("RING", "LABEL") for f in G.FEATS] + \
            [("RING", "F_o", "START", "page"), ("LABEL", "F_o", "START", "page")]


def secondary_plan():
    plan = [(X, f, "TOK", "page") for X in ("RAD", "PISO") for f in G.FEATS]
    plan += [(X, f, "START", "page") for X in ("RING", "LABEL", "RAD", "PISO") for f in ("F_otok", "F_qo")]
    plan += [(X, "F_o", "START", "page") for X in ("RAD", "PISO")]
    plan += [(X, f, "TOK", b) for b in ("bif", "scr") for X in ("RING", "LABEL", "RAD", "PISO") for f in G.FEATS]
    plan += [(X, "F_o", "START", b) for b in ("bif", "scr") for X in ("RING", "LABEL")]
    return plan


# ------------------------------------------------------------------ test B
def opener(rings_words, starts, n_draw=20000, seed=78060, pages=None):
    """rings_words: list of word-unit lists per ring; starts: index of the start word per ring."""
    rng = np.random.default_rng(seed)
    hit = np.array([G.f_otok(ws[s]) for ws, s in zip(rings_words, starts)], float)
    share = np.array([np.mean([G.f_otok(w) for w in ws]) for ws in rings_words])
    O = float(hit.sum()); E = float(share.sum())
    null = rng.binomial(1, np.broadcast_to(share, (n_draw, len(share)))).sum(1)
    p_draw = float((1 + np.sum(null >= O)) / (n_draw + 1))
    res = dict(n_rings=len(starts), O=O, E=E, null_sd=float(null.std()), p_draw=p_draw,
               start_F_o=float(np.mean([G.f_o(ws[s]) for ws, s in zip(rings_words, starts)])) if starts else None)
    if pages is not None:
        by = collections.defaultdict(float)
        for pg, h, e in zip(pages, hit, share):
            by[pg] += h - e
        d = np.array(list(by.values())); k = len(d)
        if k <= 16:
            S = ((np.arange(2 ** k)[:, None] >> np.arange(k)[None, :]) & 1) * 2 - 1
        else:
            S = rng.choice([-1, 1], size=(20000, k))
        Dn = (S * d[None, :]).sum(1)
        res.update(n_pages=k, p_sign=float(np.mean(Dn >= d.sum() - 1e-12)), page_excess=dict(zip(by.keys(), d.tolist())))
        res["p"] = max(p_draw, res["p_sign"])
    return res


def ring_sets(units, rs):
    """eligible rings, ZL-order and gap-rule starts."""
    el = [u for u in units if u["lay"] == "RING" and len(u["words"]) >= 5 and u["ln"] not in G.EXCLUDED_RINGS]
    zod = lambda pg: pg.startswith(("f70v", "f71", "f72", "f73"))
    locked = [u for u in el if rs["rings"].get(u["ln"], {}).get("locked")]
    return el, locked, zod


def run_B(units, rs, seed=78060):
    el, locked, zod = ring_sets(units, rs)
    out = {}
    out["zl_all"] = opener([u["words"] for u in el], [0] * len(el), seed=seed, pages=[u["pg"] for u in el])
    out["zl_locked"] = opener([u["words"] for u in locked], [0] * len(locked), seed=seed + 1, pages=[u["pg"] for u in locked])
    ks = [rs["rings"][u["ln"]]["k"] for u in locked]
    out["gap_locked"] = opener([u["words"] for u in locked], ks, seed=seed + 2, pages=[u["pg"] for u in locked])
    for name, f in (("zodiac", zod), ("non_zodiac", lambda pg: not zod(pg))):
        sel = [(u, k) for u, k in zip(locked, ks) if f(u["pg"])]
        out[f"gap_{name}"] = opener([u["words"] for u, _ in sel], [k for _, k in sel], seed=seed + 3, pages=[u["pg"] for u, _ in sel])
        out[f"zl_{name}_locked"] = opener([u["words"] for u, _ in sel], [0] * len(sel), seed=seed + 4, pages=[u["pg"] for u, _ in sel])
        sel2 = [u for u in el if f(u["pg"])]
        out[f"zl_{name}_all"] = opener([u["words"] for u in sel2], [0] * len(sel2), seed=seed + 5, pages=[u["pg"] for u in sel2])
    out["k0_share"] = float(np.mean([k == 0 for k in ks])) if ks else None
    out["k_offsets"] = {u["ln"]: dict(k=k, n=len(u["words"])) for u, k in zip(locked, ks)}
    # marker rule (secondary): markers recorded in ring_bands.json, mapped with the locked shift
    return out


def main():
    units = G.load_units()
    lay = np.array([u["lay"] for u in units])
    blocks = dict(page=np.array([u["pg"] for u in units]), bif=np.array([u["bif"] for u in units]),
                  scr=np.array([u["scr"] for u in units]))
    prof = profiles(units)
    json.dump(prof, open(G.RES / "profiles.json", "w"), indent=1, default=float)
    sc = {}
    prim = run_A(units, lay, blocks, PRIMARY_A, stats_cache=sc)
    sec = run_A(units, lay, blocks, secondary_plan(), seed0=78500, stats_cache=sc)
    # RING vs LABEL within page (pages with both)
    rl = []
    for i, f in enumerate(G.FEATS):
        r = G.paired_test(units, lay, blocks["page"], "RING", f, "TOK", n_perm=N_PERM, seed=78900 + i, stats=sc["TOK"], ref="LABEL", min_p=3)
        r.update(block="page", ref="LABEL"); rl.append(r)
    rs = json.load(open(G.RES / "ring_starts.json"))
    B = run_B(units, rs)
    pB = B["gap_locked"].get("p", 1.0)
    ps = [r["p"] if r.get("D") is not None else 1.0 for r in prim] + [pB]
    adj = G.holm(ps)
    for r, a in zip(prim, adj[:-1]):
        r["p_holm"] = a
    B["gap_locked"]["p_holm"] = adj[-1]
    sec_ps = [r["p"] if r.get("D") is not None else 1.0 for r in sec]
    for r, a in zip(sec, G.holm(sec_ps)):
        r["p_holm_sec"] = a
    json.dump(dict(primary=prim, secondary=sec, ring_vs_label=rl, B=B, n_perm=N_PERM), open(G.RES / "tests.json", "w"),
              indent=1, default=float)
    print("pooled", {k: (v["tokens"], round(v["F_o"], 3), round(v["F_otok"], 3), round(v["F_qo"], 3)) for k, v in prof.items()})
    for r in prim:
        if r.get("D") is None:
            print(r.get("X"), r.get("feat"), "no blocks"); continue
        print("A", r["X"], r["feat"], r["pos"], "D %+.3f" % r["D"], "pages", r["n_blocks"], "pos", r["n_pos"],
              "p_sign %.4f p_perm %.4f holm %.4f" % (r["p_sign"], r["p_perm"], r["p_holm"]))
    for k, v in B.items():
        if isinstance(v, dict) and "O" in v:
            print("B", k, "n", v["n_rings"], "O", v["O"], "E %.1f" % v["E"], "p_draw %.4g" % v["p_draw"], "p_sign %.4g" % v.get("p_sign", np.nan))
    print("B k0 share", B["k0_share"], "holm", B["gap_locked"]["p_holm"])


if __name__ == "__main__":
    main()
