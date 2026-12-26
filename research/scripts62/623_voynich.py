#!/usr/bin/env python3
"""Round 62: P1-P4 on Voynich (corpus 10b) and the standard controls.
Prereg PREREG62_DENOMINATIONS.md. Writes results62/voynich.json and results62/standard_controls.json."""
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common62 as C  # noqa: E402
L = C.L

REC = lambda t: t["se"] in C.RECIPE_SECTIONS  # noqa: E731


def tclass(fn, k):
    return lambda t: fn(t) == k


def core(name, toks, tier_fn, p3_on=True):
    t0 = time.time()
    r = {"P1b_all": C.p1b(toks, lambda t: (tier_fn(t) or 0) > 0, REC),
         "P1b_d": C.p1b(toks, tclass(tier_fn, 1), REC),
         "P2": C.p2(toks, tier_fn, scope=REC)}
    if p3_on:
        r["P3"] = C.p3(toks, {f"tier{k}": tclass(tier_fn, k) for k in (1, 2, 3)},
                       tclass(tier_fn, 0), key=name)
    print(name, round(time.time() - t0), "s", flush=True)
    return r


if __name__ == "__main__":
    v = C.voynich()
    out = {"n_tokens": len(v)}
    # ---- Voynich main
    out["P1a"] = {"main": C.p1a(v, C.tier_voynich, REC), "plain": C.p1a(v, C.tier_voynich_plain, REC),
                  "exclusive": C.p1a(v, C.tier_voynich_exclusive, REC)}
    out["main"] = core("voynich", v, C.tier_voynich)
    # ---- secondary P1b
    sec = {}
    for k in (2, 3):
        sec[f"tier{k}"] = C.p1b(v, tclass(C.tier_voynich, k), REC)
    for cu in ("A", "B"):
        sec[f"currier{cu}_all"] = C.p1b(v, lambda t: C.tier_voynich(t) > 0, REC, cell=lambda t, cu=cu: t["cu"] == cu)
        sec[f"currier{cu}_d"] = C.p1b(v, tclass(C.tier_voynich, 1), REC, cell=lambda t, cu=cu: t["cu"] == cu)
    sec["plain_d"] = C.p1b(v, tclass(C.tier_voynich_plain, 1), REC)
    out["P1b_secondary"] = sec
    # ---- secondary P2
    p2s = {"whole_book": C.p2(v, C.tier_voynich, n_perm=2000),
           "adjacent_recipe": C.p2_adjacent(v, C.tier_voynich, scope=REC),
           "plain_recipe": C.p2(v, C.tier_voynich_plain, scope=REC, n_perm=2000),
           "exclusive_recipe": C.p2(v, C.tier_voynich_exclusive, scope=REC, n_perm=2000)}
    for s in sorted({t["se"] for t in v}):
        p2s[f"section_{s}"] = C.p2(v, C.tier_voynich, scope=lambda t, s=s: t["se"] == s, n_perm=2000)
    out["P2_secondary"] = p2s
    out["P4"] = C.p4_voynich(v, C.tier_voynich)
    C.dump("voynich.json", out)

    # ---- standard controls
    import common38 as C38
    sc = {}
    targets = [C.word_share(v, lambda t, k=k: any(g in C.FAM[k] for g in t["u"])) for k in (1, 2, 3)]
    sc["voynich_family_shares"] = targets
    langs = {"latin_bede": C38.control_with_meta("latin_bede"),
             "italian_dante": C38.control_with_meta("italian_dante")}
    enc, _ = L.substitution_encrypt(langs["latin_bede"], seed=1)
    langs["encrypted_bede"] = enc
    for name, toks in langs.items():
        lt = C.match_letters(toks, targets)
        fn = C.letter_tier_fn(tuple(g for g, _ in lt))
        sc[name] = {"letters": lt, **core(name, toks, fn)}
    from sf23.nulls import timm_tokens
    sc["timm"] = core("timm", timm_tokens(v, C.SEED), C.tier_voynich)
    sc["shuffled_within_page"] = core("shuffled", L.shuffle_tokens(v, "within_page", 20261117), C.tier_voynich)
    C.dump("standard_controls.json", sc)
