#!/usr/bin/env python3
"""Round 109 core test: pairwise relabelling search at five unit levels (prereg PREREG109_PER_UNIT_KEYS.md).

For every corpus x level x pair: cross-validated role-score gain of the best relabelling of B onto A, against
30 same-key split baselines (same-unit halves, alternating A and B by seed).  Restricted searches (1, 2, 4
transpositions) at the Currier / hand / section levels.  Transitivity of the full-data maps on unit triples.

Checkpointed: one JSON line per finished job in results109/pairs_<corpus>.jsonl; reruns skip finished jobs.
Usage: 1091_pairs.py [corpus ...]   (default: all, controls first, Voynich last)
"""
import lib109 as X
import sys, json, random, collections, itertools
from multiprocessing import Pool
import numpy as np
import gen109 as Gn
import lib10 as L

log = X.Log("run1091_log.txt")
N_NULL = 30
RESTRICT = (1, 2, 4)
RESTRICT_LEVELS = ("currier", "hand", "section")
LEVELS = ("currier", "hand", "section", "bifolium", "pagegroup")
N_PAIRS_SMALL = 30      # bifolium, pagegroup
N_TRIPLES = 20
SEED = 109


# ------------------------------------------------------------------ units on the shared skeleton
def units(sk):
    U = {}
    cu = collections.defaultdict(list)
    hd = collections.defaultdict(list)
    se = collections.defaultdict(list)
    bf = collections.defaultdict(list)
    for i, t in enumerate(sk):
        if t["cu"] in ("A", "B"):
            cu[t["cu"]].append(i)
        if t["hd"] in ("1", "2", "3", "4", "5"):
            hd[t["hd"]].append(i)
        se[t["se"]].append(i)
        bf[Gn.bif(t["pg"])].append(i)
    U["currier"] = dict(cu)
    U["hand"] = dict(hd)
    U["section"] = {k: v for k, v in se.items() if len(v) >= 500}
    U["bifolium"] = {k: v for k, v in bf.items() if len(v) >= 300}
    # page groups: consecutive pages in manuscript order, within one section, merged to >= 600 tokens
    pages = collections.OrderedDict()
    for i, t in enumerate(sk):
        pages.setdefault(t["pg"], []).append(i)
    groups, cur, cur_se = [], [], None
    for pg, ix in pages.items():
        s = sk[ix[0]]["se"]
        if cur and (s != cur_se or len(cur) >= 600):
            groups.append((cur_se, cur))
            cur = []
        cur_se = s
        cur = cur + ix
    if cur:
        groups.append((cur_se, cur))
    U["pagegroup"] = {"G%02d_%s" % (k, s[:4]): ix for k, (s, ix) in enumerate(groups) if len(ix) >= 600}
    return U


def stratum(sk, ix):
    return collections.Counter((sk[i]["se"], sk[i]["cu"]) for i in ix).most_common(1)[0][0]


def design(sk):
    U = units(sk)
    rng = random.Random(SEED)
    P, T = {}, {}
    for lev in LEVELS:
        names = sorted(U[lev])
        allp = list(itertools.combinations(names, 2))
        if lev == "bifolium":
            st = {b: stratum(sk, U[lev][b]) for b in names}
            within = [p for p in allp if st[p[0]] == st[p[1]]]
            across = [p for p in allp if st[p[0]] != st[p[1]]]
            nw = min(len(within), N_PAIRS_SMALL // 2)
            P[lev] = rng.sample(within, nw) + rng.sample(across, N_PAIRS_SMALL - nw)
        elif lev == "pagegroup":
            sz = {g: len(U[lev][g]) for g in names}
            matched = [p for p in allp if max(sz[p[0]], sz[p[1]]) <= 1.5 * min(sz[p[0]], sz[p[1]])]
            P[lev] = rng.sample(matched, min(N_PAIRS_SMALL, len(matched)))
        else:
            P[lev] = allp
        allt = list(itertools.combinations(names, 3))
        T[lev] = allt if len(allt) <= N_TRIPLES else rng.sample(allt, N_TRIPLES)
    return U, P, T


# ------------------------------------------------------------------ corpora
POS_KINDS = [("full", 0), ("p2", 2), ("p4", 4), ("p8", 8), ("lav", 0)]


def corpus_list():
    C = []
    for nm in ("plain_latin", "plain_italian", "single_latin", "single_italian", "timm",
               "topic2_latin", "topic2_italian", "topicdis_latin", "topicdis_italian"):
        C.append((nm, LEVELS))
    for lang in ("latin", "italian"):
        for unit in ("section", "bifolium"):
            for kind, _ in POS_KINDS:
                C.append(("pos_%s_%s_%s" % (kind, unit, lang), (unit,)))
    C.append(("shuffled_voynich", LEVELS))
    C.append(("voynich", LEVELS))
    return C


def build(name):
    """-> (tokens, truth or None)"""
    if name == "voynich":
        return Gn.voynich(), None
    if name == "shuffled_voynich":
        return L.shuffle_tokens(Gn.voynich(), "within_page", 109010), None
    if name.startswith("plain_"):
        return Gn.plain(name[6:]), None
    if name.startswith("single_"):
        return Gn.single_key(name[7:])
    if name == "timm":
        return Gn.timm(), None
    if name.startswith("topic2_"):
        return Gn.topic_two_source(name[7:], 109020 if name.endswith("latin") else 109021)
    if name.startswith("topicdis_"):
        return Gn.topic_disjoint(name[9:], 109030 if name.endswith("latin") else 109031)
    _, kind, unit, lang = name.split("_")
    s0 = (1 if lang == "latin" else 2) * 1000 + (1 if unit == "section" else 2) * 100
    pl = Gn.plain(lang)
    if kind == "lav":
        return Gn.lavinde(pl, unit, lang, s0 + 9)
    if kind == "full":
        return Gn.planted(pl, unit, "full", 0, s0 + 1)
    return Gn.planted(pl, unit, "partial", int(kind[1:]), s0 + int(kind[1:]))


# ------------------------------------------------------------------ recovery against planted truth
def recovery(labels, pi, tA, tB):
    """Of B-labels whose plaintext differs between units (need a remap), fraction mapped onto an A-label
    with B's plaintext; plus false-move rate among labels that need no remap."""
    need = ok = keep = false = 0
    for i, g in enumerate(labels):
        lb = tB.get(g)
        if lb is None:
            continue
        if tA.get(g) != lb:
            need += 1
            ok += int(tA.get(labels[pi[i]]) == lb)
        else:
            keep += 1
            false += int(pi[i] != i)
    return {"need": need, "ok": ok, "rec": ok / need if need else None,
            "keep": keep, "false": false, "false_rate": false / keep if keep else None}


def truth_of(truth, sk, ix, unit):
    if truth is None:
        return None
    if "all" in truth:
        return truth["all"]
    fn = Gn.UNIT_FN[unit]
    k = collections.Counter(fn(sk[i]) for i in ix).most_common(1)[0][0]
    return truth.get(k)


# ------------------------------------------------------------------ jobs
_C = {}


def _corpus(name):
    if name not in _C:
        _C.clear()
        _C[name] = build(name)
    return _C[name]


def pair_job(arg):
    name, lev, a, b, ia, ib, seed, planted_unit = arg
    toks, truth = _corpus(name)
    r = X.pair_cv_test(toks, ia, ib, N_NULL, seed)
    out = {"job": "pair", "corpus": name, "level": lev, "a": a, "b": b, "nA": len(ia), "nB": len(ib),
           "K": r["K"], "gain_cv": r["gain_cv"], "gain_full": r["gain_full"], "null": r["null"],
           "moved": r["moved"], "pi": r["pi"], "labels": r["labels"]}
    if lev in RESTRICT_LEVELS:
        out["restricted"] = {}
        for k in RESTRICT:
            rr = X.pair_cv_test(toks, ia, ib, N_NULL, seed, max_swaps=k, labels=r["labels"])
            out["restricted"][k] = {"gain_cv": rr["gain_cv"], "null": rr["null"], "moved": rr["moved"]}
    if truth is not None and planted_unit:
        tA, tB = truth_of(truth, toks, ia, planted_unit), truth_of(truth, toks, ib, planted_unit)
        if tA is not None and tB is not None:
            out["recovery"] = recovery(r["labels"], r["pi"], tA, tB)
    return out


def triple_job(arg):
    name, lev, names, ixs = arg
    toks, _ = _corpus(name)
    labels = X.label_set([X.words_of(toks, ix) for ix in ixs])
    t, n = X.triple_maps(toks, ixs[0], ixs[1], ixs[2], labels)
    return {"job": "triple", "corpus": name, "level": lev, "units": list(names), "trans": t, "n_moved": n}


def key_of(d):
    if d["job"] == "pair":
        return ("pair", d["level"], d["a"], d["b"])
    return ("triple", d["level"], tuple(d["units"]))


def run_corpus(name, levels, U, P, T):
    path = X.RES / ("pairs_%s.jsonl" % name)
    done = set()
    if path.exists():
        for line in open(path):
            done.add(key_of(json.loads(line)))
    planted_unit = None
    if name.startswith("pos_"):
        planted_unit = name.split("_")[2]
    elif name.startswith(("single_", "topic")):
        planted_unit = "all"
    jobs = []
    for li, lev in enumerate(levels):
        for k, (a, b) in enumerate(P[lev]):
            if ("pair", lev, a, b) in done:
                continue
            seed = SEED * 100000 + LEVELS.index(lev) * 1000 + k
            jobs.append((pair_job, (name, lev, a, b, U[lev][a], U[lev][b], seed, planted_unit)))
        for tr in T[lev]:
            if ("triple", lev, tuple(tr)) in done:
                continue
            jobs.append((triple_job, (name, lev, tr, [U[lev][x] for x in tr])))
    log(name, "jobs to run", len(jobs), "done", len(done))
    if not jobs:
        return
    with Pool(2) as pool, open(path, "a") as f:
        for d in pool.imap_unordered(_dispatch, jobs, chunksize=1):
            f.write(json.dumps(X.clean(d)) + "\n")
            f.flush()
            if d["job"] == "pair":
                null = np.asarray(d["null"])
                log(name, d["level"], d["a"], d["b"], "cv %.4f null %.4f+-%.4f moved %d" %
                    (d["gain_cv"], null.mean(), null.std(), len(d["moved"])),
                    ("rec %s" % d["recovery"]["rec"]) if "recovery" in d else "")
            else:
                log(name, d["level"], "triple", d["units"], "trans", d["trans"], "n", d["n_moved"])


def _dispatch(fa):
    f, a = fa
    return f(a)


def main():
    sk = Gn.voynich()
    U, P, T = design(sk)
    X.jdump({"units": {lev: {k: len(v) for k, v in U[lev].items()} for lev in LEVELS},
             "pairs": {lev: P[lev] for lev in LEVELS}, "triples": {lev: T[lev] for lev in LEVELS}},
            "design.json")
    want = sys.argv[1:]
    for name, levels in corpus_list():
        if want and name not in want:
            continue
        run_corpus(name, levels, U, P, T)
    log("finished", want or "all")


if __name__ == "__main__":
    main()
