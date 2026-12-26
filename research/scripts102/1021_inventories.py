#!/usr/bin/env python3
"""Round 102 part B (+ section 6d): alternative inventories scored by held-out code length (I1).

Stages:  python3 scripts102/1021_inventories.py [pc] [controls] [voynich] [summary]
Every evaluation is one job; results are appended to results102/work/jobs_B.jsonl and skipped on
resume (checkpointing).  2 worker processes, nice 10 (set by the caller).
"""
import collections
import itertools
import json
import multiprocessing as mp
import random
import sys
import time

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402

WORK = K.RES / "work"
JOBS = WORK / "jobs_B.jsonl"
N_NULL = 30
N_NULL_PT = 100
PC_TEXTS = ["latin_bede", "latin_caesar", "encrypted_bede", "italian_prose"]
CONTROLS = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose", "encrypted_bede", "timm",
            "shuffled_voynich"]

# ------------------------------------------------------------------ texts (cached per process)
_T = {}


def distort(recs, seed=K.SEED):
    """PC-B distortion: noise, merges u=n and c=t, capitals on paragraph-initial words, a -> a1/a2,
    word-final s -> s$.  Returns (recs, base map unit->true base)."""
    rng = random.Random(seed)
    look = dict(c="e", e="c", n="u", u="n", i="l", l="i", r="t", t="r")
    out = []
    for r in recs:
        u = list(r["u"])
        if rng.random() < 0.01:
            idx = [i for i, x in enumerate(u) if x in look]
            if idx:
                i = rng.choice(idx)
                u[i] = look[u[i]]
        u = ["un" if x in ("u", "n") else ("ct" if x in ("c", "t") else x) for x in u]
        if r["pi"] and u:
            u[0] = u[0] + "^"
        u = [("a1" if rng.random() < 0.5 else "a2") if x == "a" else x for x in u]
        if u and u[-1] == "s":
            u[-1] = "s$"
        out.append(dict(r, u=u))
    return out


def base_of_pc(x):
    if x in ("a1", "a2"):
        return "a"
    if x == "s$":
        return "s"
    if x.endswith("^"):
        b = x[:-1]
        return "a" if b in ("a1", "a2") else b
    return x


def text(tid):
    if tid in _T:
        return _T[tid]
    kind, name = tid.split(":", 1)
    if kind == "voy" and name not in K.CARVINGS:
        register_null_carvings()
    if kind == "voy":
        recs = K.voynich(name)
    elif kind == "ctl":
        recs = K.control(name)
    elif kind == "pc":
        recs = distort(K.control(name))
    else:
        raise ValueError(tid)
    K.rare_map(recs)
    _T[tid] = (recs, K.folds(recs))
    return _T[tid]


def true_groups_pc(recs):
    units = K.unit_counts(recs)
    by = collections.defaultdict(set)
    for u in units:
        if u == K.RARE:
            continue
        by[base_of_pc(u)].add(u)
    out = []
    for b, mem in sorted(by.items()):
        if len(mem) > 1 or (mem and b not in mem):
            g = set(mem)
            if b in units:
                g.add(b)
            if len(g) > 1:
                out.append(tuple(sorted(g)))
    return out


# ------------------------------------------------------------------ jobs
def job_key(j):
    return json.dumps([j["tid"], j.get("groups"), j.get("hand"), j.get("tag")], sort_keys=True)


def run_job(j):
    recs, fids = text(j["tid"])
    t0 = time.time()
    groups = [tuple(g) for g in j["groups"]] if j.get("groups") else None
    if j.get("hand"):
        h = j["hand"]
        bits, n = K.code_length_split(recs, [r["hd"] != h for r in recs], [r["hd"] == h for r in recs], groups)
    else:
        bits, n = K.code_length(recs, fids, groups)
    out = dict(j, bits=bits, n=n, secs=round(time.time() - t0, 1))
    if j.get("secondary"):
        out["sec"] = K.secondary(K.apply_groups(recs, groups) if groups else recs)
    return out


def load_done():
    done = {}
    if JOBS.exists():
        for line in JOBS.open():
            r = json.loads(line)
            done[job_key(r)] = r
    return done


def run_all(jobs, workers=2):
    done = load_done()
    todo, seen = [], set()
    for j in jobs:
        k = job_key(j)
        if k not in done and k not in seen:
            todo.append(j)
            seen.add(k)
    print(f"{len(jobs)} jobs, {len(todo)} to run", flush=True)
    WORK.mkdir(parents=True, exist_ok=True)
    # group by text so a worker reuses its loaded text
    todo.sort(key=lambda j: j["tid"])
    t0 = time.time()
    with mp.Pool(workers) as pool, JOBS.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(run_job, todo, chunksize=4)):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            done[job_key(r)] = r
            if i % 20 == 0:
                el = time.time() - t0
                print(f"  {i + 1}/{len(todo)} done, {el / 60:.1f} min, eta {el / (i + 1) * (len(todo) - i - 1) / 60:.1f} min",
                      flush=True)
    return done


def null_groups(groups, counts, seed, rare_common=False):
    rng = random.Random(seed)
    if not rare_common:
        return K.matched_random_groups(groups, counts, rng)
    # section 6d: a pair with a common member (>= 2000) -> random (rare 100-1000, common >= 2000) pair
    rare = [u for u, c in counts.items() if 100 <= c <= 1000 and u != K.RARE]
    com = [u for u, c in counts.items() if c >= 2000 and u != K.RARE]
    for _ in range(1000):
        out, used, ok = [], set(), True
        for g in groups:
            if any(counts[u] >= 2000 for u in g):
                a = rng.choice([u for u in rare if u not in used])
                b = rng.choice([u for u in com if u not in used])
                new = (a, b)
            else:
                try:
                    new = K.matched_random_groups([g], counts, rng, exclude=(K.RARE,) + tuple(used))[0]
                except RuntimeError:
                    ok = False
                    break
            used.update(new)
            out.append(tuple(new))
        if ok and {frozenset(x) for x in out} != {frozenset(x) for x in groups}:
            return out
    raise RuntimeError("rare/common null")


# ------------------------------------------------------------------ stage definitions
def pc_jobs():
    jobs = []
    for name in PC_TEXTS:
        tid = "pc:" + name
        recs, _ = text(tid)
        counts = K.unit_counts(recs)
        tg = true_groups_pc(recs)
        cand = {"identity": None, "TRUE": tg}
        for g in tg:
            cand["true:" + "=".join(g)] = [g]
        for w in (("a1", "o"), ("e", "i"), ("d", "l")):
            if all(u in counts for u in w):
                cand["wrong:" + "=".join(w)] = [w]
        for tag, g in cand.items():
            jobs.append(dict(tid=tid, groups=g, tag=tag))
        for s in range(N_NULL):
            jobs.append(dict(tid=tid, groups=null_groups(tg, counts, 1000 + s), tag=f"null:TRUE:{s}"))
    return jobs


def control_jobs():
    jobs = []
    for name in CONTROLS:
        tid = "ctl:" + name
        recs, _ = text(tid)
        counts = K.unit_counts(recs)
        jobs.append(dict(tid=tid, groups=None, tag="identity"))
        rng = random.Random(2000)
        pool = sorted(u for u in counts if u != K.RARE and counts[u] >= K.RARE_MIN)
        got = set()
        while len(got) < 30:
            a = rng.choice(pool)
            cand = [b for b in pool if b != a and counts[a] / 2 <= counts[b] <= counts[a] * 2]
            if not cand:
                continue
            g = tuple(sorted((a, rng.choice(cand))))
            if g in got:
                continue
            got.add(g)
            jobs.append(dict(tid=tid, groups=[g], tag="randpair:" + "=".join(g)))
    return jobs


MERGES = {
    "M1": [("a", "o")], "M2": [("r", "s")], "M3": [("ch", "sh")], "M4": [("e", "c")],
    "M6": [("k", "t"), ("cth", "ckh")], "M7": [("p", "f"), ("cph", "cfh")],
    "M8": [("t", "p"), ("cth", "cph")], "M9": [("k", "f"), ("ckh", "cfh")],
    "M10": [("t", "p"), ("cth", "cph"), ("k", "f"), ("ckh", "cfh")],
    "M11": [("t", "f"), ("cth", "cfh")], "M12": [("k", "p"), ("ckh", "cph")],
    "M13": [("a", "o"), ("r", "s"), ("e", "c")],
    "M14": [("ch", "sh"), ("cth", "ckh", "cph", "cfh")],
}
PT_SETS = ("M8", "M9", "M10", "M11", "M12")
TOP_BIGRAMS = 40


def carving_multis():
    return {c: set(v["multi"]) | ({v["runs"] * 2, v["runs"] * 3} if v.get("runs") else set())
            for c, v in K.CARVINGS.items()}


def bigram_strings():
    recs, _ = text("voy:C0")
    c = collections.Counter()
    for r in recs:
        u = r["u"]
        for a, b in zip(u, u[1:]):
            if K.RARE not in (a, b) and not a.startswith("@") and not b.startswith("@") and "'" not in (a, b):
                c[a + b] += 1
    return [s for s, _ in c.most_common(TOP_BIGRAMS)]


def register_null_carvings(seed_base=3000):
    """Null carvings for C1..C6 as extra CARVINGS entries 'N<c>_<s>' (deterministic)."""
    ms = carving_multis()
    m0 = ms["C0"]
    bis = bigram_strings()
    out = {}
    for c in ("C1", "C2", "C3", "C4", "C5", "C6"):
        R, A = m0 - ms[c], ms[c] - m0
        rng = random.Random(seed_base + int(c[1:]))
        seen = set()
        removable = sorted(m0)
        addable = [b for b in bis if b not in m0 and b not in ms[c]]
        n_comb = len(list(itertools.combinations(removable, len(R)))) * max(1, len(list(itertools.combinations(addable, len(A)))))
        target = min(N_NULL, n_comb - 1)
        while len(seen) < target:
            rem = tuple(sorted(rng.sample(removable, len(R))))
            add = tuple(sorted(rng.sample(addable, len(A))))
            if (rem, add) in seen or (set(rem) == R and set(add) == A):
                continue
            seen.add((rem, add))
        for s, (rem, add) in enumerate(sorted(seen)):
            name = f"N{c}_{s}"
            multi = sorted((m0 - set(rem)) | set(add), key=len, reverse=True)
            K.CARVINGS[name] = dict(multi=multi)
            out[name] = dict(base=c, removed=rem, added=add)
    return out


def voynich_jobs():
    jobs = []
    nullc = register_null_carvings()
    for c in K.CARVINGS:
        if c.startswith("N"):
            jobs.append(dict(tid="voy:" + c, groups=None, tag="nullcarve:" + c, secondary=True))
        else:
            jobs.append(dict(tid="voy:" + c, groups=None, tag="carve:" + c, secondary=True))
            for h in ("1", "2", "3", "4", "5"):
                jobs.append(dict(tid="voy:" + c, groups=None, tag="carve:" + c, hand=h))
    recs, _ = text("voy:C1")
    counts = K.unit_counts(recs)
    sets = dict(MERGES)
    for name, g in sets.items():
        jobs.append(dict(tid="voy:C1", groups=g, tag="merge:" + name, secondary=True))
        for h in ("1", "2", "3", "4", "5"):
            jobs.append(dict(tid="voy:C1", groups=g, tag="merge:" + name, hand=h))
        rc = name in PT_SETS
        for s in range(N_NULL_PT if rc else N_NULL):
            jobs.append(dict(tid="voy:C1", groups=null_groups(g, counts, 4000 + 37 * int(name[1:]) + s, rare_common=rc),
                             tag=f"null:{name}:{s}", secondary=(s < N_NULL)))
    jobs.append(dict(tid="voy:C1", groups=None, tag="identity:C1", secondary=True))
    for h in ("1", "2", "3", "4", "5"):
        jobs.append(dict(tid="voy:C1", groups=None, tag="identity:C1", hand=h))
    # M5: i-strokes collapsed on C5
    recs5, _ = text("voy:C5")
    c5 = K.unit_counts(recs5)
    g5 = [tuple(u for u in ("i", "ii", "iii") if u in c5)]
    jobs.append(dict(tid="voy:C5", groups=g5, tag="merge:M5", secondary=True))
    for h in ("1", "2", "3", "4", "5"):
        jobs.append(dict(tid="voy:C5", groups=g5, tag="merge:M5", hand=h))
    for s in range(N_NULL):
        jobs.append(dict(tid="voy:C5", groups=null_groups(g5, c5, 5000 + s), tag=f"null:M5:{s}", secondary=True))
    K.dump(WORK / "null_carvings.json", nullc)
    return jobs


def a_merge_jobs():
    p = K.RES / "partA_summary.json"
    if not p.exists():
        return []
    a = json.loads(p.read_text())
    if not a.get("gate_A_pass") or not a.get("a_merge"):
        return []
    recs, _ = text("voy:C1")
    counts = K.unit_counts(recs)
    g = [tuple(x) for x in a["a_merge"] if all(u in counts for u in x)]
    if not g:
        return []
    MERGES["M15"] = g
    jobs = [dict(tid="voy:C1", groups=g, tag="merge:M15", secondary=True)]
    for h in ("1", "2", "3", "4", "5"):
        jobs.append(dict(tid="voy:C1", groups=g, tag="merge:M15", hand=h))
    for s in range(N_NULL):
        jobs.append(dict(tid="voy:C1", groups=null_groups(g, counts, 6000 + s), tag=f"null:M15:{s}", secondary=True))
    return jobs


def behaviour_merge_jobs():
    p = K.RES / "behaviour.json"
    if not p.exists():
        return []
    b = json.loads(p.read_text())
    if not b.get("gate_A2_pass") or not b.get("m16"):
        return []
    recs, _ = text("voy:C1")
    counts = K.unit_counts(recs)
    g = [tuple(x) for x in b["m16"] if all(u in counts for u in x)]
    if not g:
        return []
    MERGES["M16"] = g
    jobs = [dict(tid="voy:C1", groups=g, tag="merge:M16", secondary=True)]
    for h in ("1", "2", "3", "4", "5"):
        jobs.append(dict(tid="voy:C1", groups=g, tag="merge:M16", hand=h))
    for s in range(N_NULL):
        jobs.append(dict(tid="voy:C1", groups=null_groups(g, counts, 7000 + s), tag=f"null:M16:{s}", secondary=True))
    return jobs


if __name__ == "__main__":
    stages = sys.argv[1:] or ["pc", "controls", "voynich"]
    jobs = []
    if "pc" in stages:
        jobs += pc_jobs()
    if "controls" in stages:
        jobs += control_jobs()
    if "voynich" in stages:
        jobs += voynich_jobs()
    if "bmerge" in stages:
        jobs += behaviour_merge_jobs()
    if "amerge" in stages:
        register_null_carvings()
        jobs += a_merge_jobs()
    run_all(jobs)
