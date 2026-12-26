#!/usr/bin/env python3
"""Round 12, step 4: hypothesis C, marker glyphs.

  1. reference: light statistics of 4 languages x 30 seeds (untransformed)
  2. positive controls: exact recovery by stripping planted markers; blind greedy strip
     search (power) on marker-planted language and on unmarked language (false positives);
     blind split search for markers that replace spaces
  3. Voynich: every subset of {qo, n, y, gallows, line_initial} stripped, against 30
     random removals of the same size and against single-glyph strips of every glyph;
     own-shuffle nulls; blind greedy strip; marker-as-split readings
  4. line-initial glyph test (criterion C_line) with planted control
Output: results12/markers.json      Run: python3 scripts12/123_markers.py [n_greedy_seeds]
"""
import itertools
import multiprocessing as mp
import pathlib
import random
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from spacing import common as C, fit as F, stats as S, tokens_ops as O, transforms as T  # noqa: E402
from spacing.criteria import LIGHT_STATS, N_SEEDS  # noqa: E402

L = C.L
REF = {}


def ref_job(args):
    lang, seed = args
    return lang, seed, S.light(C.lay(C.sample_words(lang, seed, C.n_target()), seed))


def dist(st, exclude=()):
    return F.nearest_language(st, REF["mu"], REF["sd"], LIGHT_STATS, exclude)[0]


def glyph_freq(tokens):
    c = Counter(u for t in tokens for u in t["u"])
    n = sum(c.values())
    return {g: v / n for g, v in c.items()}


def greedy_strip(tokens, exclude=(), min_freq=0.02, max_steps=4, tol=0.05):
    """Blind search: strip the glyph whose removal most reduces the distance to the
    nearest language; stop when the best step gains less than tol (relative)."""
    cur, d0 = tokens, dist(S.light(tokens), exclude)
    path, d = [], d0
    for _ in range(max_steps):
        best = None
        for g, fr in glyph_freq(cur).items():
            if fr < min_freq:
                continue
            t2 = O.strip_units(cur, [g])
            d2 = dist(S.light(t2), exclude)
            if best is None or d2 < best[0]:
                best = (d2, g, t2)
        if best is None or best[0] > d * (1 - tol):
            break
        d, cur = best[0], best[2]
        path.append(best[1])
    return {"start": d0, "end": d, "stripped": path}


def split_tokens(tokens, g, where, keep):
    """De-space each line segment, then cut before/after every g (g kept or deleted)."""
    def fn(words, rng):
        out, cur = [], []
        for u in (x for w in words for x in w):
            if u == g:
                if where == "before":
                    if cur:
                        out.append(cur)
                    cur = [u] if keep else []
                else:
                    if keep:
                        cur.append(u)
                    if cur:
                        out.append(cur)
                    cur = []
            else:
                cur.append(u)
        if cur:
            out.append(cur)
        return out or [[x for w in words for x in w]]
    return O.respace(tokens, fn, 0)


def control_job(args):
    kind, lang, seed, cname = args
    voy_len = [len(t["u"]) for t in C.voynich()]
    A, B, Cc = T.build(voy_len)
    words = C.sample_words(lang, seed, 2 * C.n_target())
    base = C.lay(words, seed)
    if kind == "false_positive":
        g = greedy_strip(base, exclude=(lang,))
        return kind, lang, seed, cname, g
    planted = T.PLANTED[cname]
    marked_words = Cc[cname][0]([list(w) for w in words], random.Random(f"{cname}:{lang}:{seed}"))
    marked = C.lay(marked_words, seed)
    res = {"d_base_loo": dist(S.light(base), (lang,)), "d_marked_loo": dist(S.light(marked), (lang,))}
    if cname.startswith("space_marker"):
        rec = T.split_on_marker(marked_words, "1")
        res["exact_recovery"] = rec[:5000] == [list(w) for w in words[:5000]]
        cands = [g for g, fr in glyph_freq(marked).items() if fr >= 0.02]
        ds = {g: dist(S.light(split_tokens(marked, g, "after", False)), (lang,)) for g in cands}
        best = min(ds, key=ds.get)
        res.update({"split_best": best, "split_best_d": ds[best], "split_hit": best == "1"})
    else:
        rec = T.strip_symbols(marked_words, planted)
        res["exact_recovery"] = rec[:5000] == [list(w) for w in words[:5000]]
        g = greedy_strip(marked, exclude=(lang,))
        res.update({"greedy": g, "greedy_exact": set(g["stripped"]) == planted,
                    "greedy_found_all": planted <= set(g["stripped"])})
    return kind, lang, seed, cname, res


def voy_job(args):
    kind, payload = args
    voy = C.voynich()
    if kind == "strip":
        names = payload
        t = O.strip_classes(voy, names)
        st = S.light(t)
        n_rm = O.n_glyphs(voy) - O.n_glyphs(t)
        rnd = [dist(S.light(O.remove_random(voy, n_rm, 500 + s))) for s in range(N_SEEDS)]
        null = L.null_dist(S.light, t, "glyph_within_word", n_seeds=N_SEEDS)
        return kind, "+".join(names), {
            "stats": st, "n_removed": n_rm, "d": dist(st),
            "random_removal_d": rnd, "nearest": F.nearest_language(st, REF["mu"], REF["sd"], LIGHT_STATS)[1],
            "null_glyph_within_word": {k: null[k] for k in LIGHT_STATS}}
    if kind == "single":
        g = payload
        st = S.light(O.strip_units(voy, [g]))
        return kind, g, {"stats": st, "d": dist(st)}
    if kind == "split":
        g, where, keep = payload
        t = split_tokens(voy, g, where, keep)
        st = S.light(t)
        return kind, f"{g}:{where}:{'keep' if keep else 'drop'}", {"stats": st, "d": dist(st)}
    if kind == "greedy":
        return kind, "greedy", greedy_strip(voy, min_freq=0.01, max_steps=8)


def line_initial_stat(tokens, strip_pos):
    """Share of tokens at line position k (0 or 1) whose type occurs at any other line
    position, as written and after deleting the token's first glyph."""
    pos, prev, k = [], None, 0
    for t in tokens:
        k = 0 if t["ln"] != prev else k + 1
        prev = t["ln"]
        pos.append(k)
    other = {t["w"] for t, p in zip(tokens, pos) if p != strip_pos}
    tgt = [t for t, p in zip(tokens, pos) if p == strip_pos and len(t["u"]) >= 2]
    return {"as_written": sum(t["w"] in other for t in tgt) / len(tgt),
            "first_glyph_removed": sum("".join(t["u"][1:]) in other for t in tgt) / len(tgt),
            "n": len(tgt)}


def line_job(args):
    name, seed, plant = args
    toks = C.voynich() if name == C.VOY else L.load_corpus(name)
    if plant:
        rng = random.Random(f"plant:{name}:{seed}")
        letters = [u for t in toks[:5000] for u in t["u"]]
        for t in toks:
            if t["li"]:
                t["u"] = [rng.choice(letters)] + t["u"]
                t["w"] = "".join(t["u"])
    return name, seed, plant, {"pos0": line_initial_stat(toks, 0), "pos1": line_initial_stat(toks, 1)}


def init_ref(ref):
    REF.update(ref)


def main():
    n_greedy = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out = {}
    pool = mp.Pool(C.N_WORKERS)
    # 1. reference
    samples = {}
    for lang, seed, st in pool.imap_unordered(ref_job, [(l, s) for l in C.LANGS for s in range(N_SEEDS)]):
        for k in LIGHT_STATS:
            samples.setdefault(lang, {}).setdefault(k, []).append(st[k])
    mu, sd = F.reference(samples, LIGHT_STATS, C.LANGS)
    REF.update({"mu": mu, "sd": sd})
    pool.close()
    pool = mp.Pool(C.N_WORKERS, initializer=init_ref, initargs=(dict(REF),))
    out["reference"] = {"mu": mu, "sd": sd}
    out["language_loo_distance"] = {l: dist(mu[l], (l,)) for l in C.LANGS}
    voy = C.voynich()
    out["voynich_written"] = {"stats": S.light(voy), "d": dist(S.light(voy))}

    # 2. controls
    jobs = [("marker", l, s, c) for c in T.PLANTED for l in C.LANGS for s in range(n_greedy)]
    jobs += [("false_positive", l, s, None) for l in C.LANGS for s in range(n_greedy)]
    ctrl = {}
    for kind, lang, seed, cname, res in pool.imap_unordered(control_job, jobs):
        ctrl.setdefault(cname or "unmarked", {}).setdefault(lang, []).append(res)
        print(kind, lang, seed, cname, flush=True)
    out["controls"] = ctrl
    out["n_greedy_seeds"] = n_greedy

    # 3. Voynich
    classes = list(O.CLASSES)
    subsets = [list(c) for r in range(1, len(classes) + 1) for c in itertools.combinations(classes, r)]
    subsets += [["gallows_ext"], ["qo", "n", "y", "gallows_ext", "line_initial"]]
    jobs = [("strip", s) for s in subsets]
    freq = glyph_freq(voy)
    big = [g for g, f in freq.items() if f >= 0.005]
    jobs += [("single", g) for g in big]
    for g in big:
        jobs += [("split", (g, "after", False)), ("split", (g, "before", False)),
                 ("split", (g, "after", True)), ("split", (g, "before", True))]
    jobs.append(("greedy", None))
    vres = {}
    for kind, key, res in pool.imap_unordered(voy_job, jobs):
        vres.setdefault(kind, {})[key] = res
        print(kind, key, flush=True)
    out["voynich"] = vres
    # how well do the candidate glyphs coincide with written spaces
    pt = S.position_table(voy)
    out["voynich_positions"] = {g: {"initial": c[0] / sum(c), "medial": c[1] / sum(c),
                                    "final": c[2] / sum(c), "n": sum(c)}
                                for g, c in pt.items() if sum(c) >= 500}

    # 4. line-initial
    jobs = [(C.VOY, 0, False)] + [(l, 0, False) for l in C.LANGS]
    jobs += [(l, s, True) for l in C.LANGS for s in range(N_SEEDS)]
    li = {}
    for name, seed, plant, res in pool.imap_unordered(line_job, jobs):
        li.setdefault(name, {}).setdefault("planted" if plant else "written", []).append(res)
    out["line_initial"] = li
    li_null = L.null_dist(lambda t: {f"{p}_{k}": v for p, d in (("pos0", line_initial_stat(t, 0)),
                                                                   ("pos1", line_initial_stat(t, 1)))
                                     for k, v in d.items()}, voy, "within_line", n_seeds=N_SEEDS)
    out["line_initial_voynich_null_within_line"] = li_null
    pool.close()
    C.save("markers.json", out)
    print("done")


if __name__ == "__main__":
    main()
