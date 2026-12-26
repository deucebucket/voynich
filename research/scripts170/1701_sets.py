#!/usr/bin/env python3
"""Round 170 Arm A: split batteries for real hands, V-RECUT, poured controls, shuffled Voynich and planted mixtures.

Usage (PYTHONHASHSEED=0 is set by the launcher): python3 1701_sets.py <family> [--workers N] [--seeds N]
families: real | recut | latin | italian | enc | timm | shuf | plants
Writes one JSON per (set, seed) to data170/sets/, skipping files that exist (resumable).
Design: PREREG170_PER_HAND_CONSTRAINTS.md section 3.
"""
import argparse
import multiprocessing as mp
import random
import sys
import time
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib170 as X  # noqa: E402

L = X.L
K51 = X.K51
SETS = X.SETS
SETS.mkdir(parents=True, exist_ok=True)

_G = {}


def real_tokens():
    if "rt" not in _G:
        run, groups = X.page_groups()
        _G["rt"] = {h: [t for t in run if t["pg"] in groups[h]] for h in X.HANDS}
        _G["pages"] = {h: groups[h] for h in X.HANDS}
    return _G["rt"], _G["pages"]


def source_words(name, seed):
    if name in ("latin", "italian"):
        key = "latin_bede" if name == "latin" else "italian_dante"
        if key not in _G:
            _G[key] = L.bede_words(key)
        return _G[key]
    if name == "enc":
        if "enc" not in _G:
            _G["enc"] = [list(t["u"]) for t in K51.control("encrypted_bede")]
        return _G["enc"]
    raise ValueError(name)


def pour_job(family, seed):
    toks, pages = real_tokens()
    rng = random.Random(170000 + seed * 7)
    out_toks = {}
    if family in ("latin", "italian", "enc"):
        words = source_words(family, seed)
        n = len(words)
        off = rng.randrange(n)
        order = list(X.HANDS)
        rng.shuffle(order)
        pos = off
        for h in order:
            k = len(toks[h])
            chunk = [words[(pos + i) % n] for i in range(k)]
            pos += k
            out_toks[h] = L.lay_text(toks[h], chunk)
    elif family == "timm":
        tm = K51.with_par(K51.C.C36.timm_tokens(K51.voynich(), 1000 + seed))
        for h in X.HANDS:
            out_toks[h] = [t for t in tm if t["pg"] in pages[h]]
    elif family == "shuf":
        sh = L.L.shuffle_tokens(L.voynich(), "within_page", 170500 + seed)
        for h in X.HANDS:
            out_toks[h] = [t for t in sh if t["pg"] in pages[h]]
    else:
        raise ValueError(family)
    errs = {}
    res = {}
    for h in X.HANDS:
        e = []
        res[h] = X.battery_split(out_toks[h], X.real_sides(h), e)
        errs[h] = e
    return {"family": family, "seed": seed, "hands": res, "errors": errs,
            "n_tokens": {h: len(out_toks[h]) for h in X.HANDS}}


# ------------------------------------------------------------------ V-RECUT
def recut_groups(seed, attempt=0):
    toks, pages = real_tokens()
    order, meta = L.page_meta()
    pc = {}
    for h in X.HANDS:
        for t in toks[h]:
            pc[t["pg"]] = pc.get(t["pg"], 0) + 1
    bif = {}
    for h in X.HANDS:
        for p in sorted(pages[h]):
            bif.setdefault(meta[p][1], []).append(p)
    keys = sorted(bif, key=str)
    rng = random.Random(170100 + seed + 100000 * attempt)
    rng.shuffle(keys)
    target = {h: len(toks[h]) for h in X.HANDS}
    fill = {h: 0 for h in X.HANDS}
    grp = {h: set() for h in X.HANDS}
    for b in keys:
        n = sum(pc[p] for p in bif[b])
        h = max(X.HANDS, key=lambda g: (target[g] - fill[g], g))
        fill[h] += n
        grp[h].update(bif[b])
    return grp, pc


def recut_tokens(seed, attempt=0):
    grp, _ = recut_groups(seed, attempt)
    run, _g = X.page_groups()
    return grp, {h: [t for t in run if t["pg"] in grp[h]] for h in X.HANDS}


def recut_sides(seed, h, grp, toks):
    gi = X.HAND_INDEX[h]
    return [X.hand_split(grp[h], 170000 + seed * 100 + gi * 20 + s, X.tol_of(len(toks[h]))) for s in range(X.K_SPLITS)]


def recut_job(seed):
    # an assignment whose pseudo-hand cannot be split within the token cap is redrawn (attempt recorded)
    for attempt in range(20):
        try:
            grp, toks = recut_tokens(seed, attempt)
            sides = {h: recut_sides(seed, h, grp, toks) for h in X.HANDS}
            break
        except RuntimeError:
            continue
    else:
        raise RuntimeError(f"recut seed {seed}: no splittable assignment in 20 attempts")
    res, errs = {}, {}
    for h in X.HANDS:
        e = []
        res[h] = X.battery_split(toks[h], sides[h], e)
        errs[h] = e
    return {"family": "recut", "seed": seed, "attempt": attempt, "hands": res, "errors": errs,
            "n_tokens": {h: len(toks[h]) for h in X.HANDS}}


# ------------------------------------------------------------------ plants
def page_tokens(toks):
    d = {}
    for i, t in enumerate(toks):
        d.setdefault(t["pg"], []).append(i)
    return d


def apply_plant(toks, kind, frac, seed):
    rng = random.Random(170900 + seed)
    byp = page_tokens(toks)
    pgs = sorted(byp)
    chosen = rng.sample(pgs, max(1, round(frac * len(pgs))))
    out = list(toks)
    bede = L.bede_words("latin_bede")
    for p in chosen:
        idx = byp[p]
        sub = [toks[i] for i in idx]
        if kind == "ORDER":
            new = L.L.shuffle_tokens(sub, "within_page", 170700 + seed)
        elif kind == "FORM":
            new = L.L.shuffle_tokens(sub, "glyph_within_word", 170800 + seed)
        elif kind == "LINE":
            lines = []
            for t in sub:
                if not lines or lines[-1][0] != t["ln"]:
                    lines.append([t["ln"], 0])
                lines[-1][1] += 1
            lens = [n for _, n in lines]
            rng.shuffle(lens)
            new, k = [], 0
            for li, n in enumerate(lens):
                for j in range(n):
                    t = dict(sub[k])
                    t["ln"] = f"{p}:X{li}"
                    t["li"] = (j == 0)
                    t["lf"] = (j == n - 1)
                    new.append(t)
                    k += 1
        elif kind == "SPLICE":
            off = rng.randrange(len(bede))
            new = L.lay_text(sub, [bede[(off + i) % len(bede)] for i in range(len(sub))])
        else:
            raise ValueError(kind)
        for i, t in zip(idx, new):
            out[i] = t
    return out


PLANTS = {"ORDER50": ("ORDER", 0.5), "ORDER100": ("ORDER", 1.0), "FORM50": ("FORM", 0.5),
          "FORM100": ("FORM", 1.0), "LINE50": ("LINE", 0.5), "LINE100": ("LINE", 1.0),
          "SPLICE33": ("SPLICE", 0.33)}


def plant_job(name, seed):
    base = X.SETS / f"recut_{seed}.json"
    import json
    b = json.load(open(base))
    grp, toks = recut_tokens(seed, b.get("attempt", 0))
    kind, frac = PLANTS[name]
    t3 = apply_plant(toks["H3"], kind, frac, seed)
    e = []
    r3 = X.battery_split(t3, recut_sides(seed, "H3", grp, toks), e)
    hands = {"H1": b["hands"]["H1"], "H2": b["hands"]["H2"], "H3": r3}
    return {"family": name, "seed": seed, "hands": hands, "errors": {"H3": e}}


def real_job(_):
    toks, pages = real_tokens()
    res, full, errs = {}, {}, {}
    for h in X.HANDS:
        e = []
        res[h] = X.battery_split(toks[h], X.real_sides(h), e)
        errs[h] = e
        full[h] = X.clean_bat(L.battery(toks[h], []))
    return {"family": "real", "seed": 0, "hands": res, "full": full, "errors": errs,
            "n_tokens": {h: len(toks[h]) for h in X.HANDS}}


def run_one(args):
    fam, seed = args
    path = SETS / f"{fam}_{seed}.json"
    if path.exists():
        return fam, seed, 0.0
    t0 = time.time()
    if fam == "real":
        r = real_job(seed)
    elif fam == "recut":
        r = recut_job(seed)
    elif fam in PLANTS:
        r = plant_job(fam, seed)
    else:
        r = pour_job(fam, seed)
    X.save_json(r, path)
    return fam, seed, time.time() - t0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("family")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--seeds", type=int, default=30)
    a = ap.parse_args()
    fams = list(PLANTS) if a.family == "plants" else [a.family]
    jobs = [(f, s) for f in fams for s in (range(1) if f == "real" else range(a.seeds))]
    real_tokens()
    L.voynich()
    for h in X.HANDS:
        X.real_sides(h)
    t0 = time.time()
    with mp.get_context("fork").Pool(a.workers) as pool:
        for fam, seed, dt in pool.imap_unordered(run_one, jobs):
            print(f"{time.time() - t0:7.0f}s {fam} {seed} {dt:.0f}s", flush=True)
