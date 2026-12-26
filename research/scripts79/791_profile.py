#!/usr/bin/env python3
"""Round 79 profile measures (prereg scripts79/PREREG79_ISOLATING_PROFILE.md).

Seven measures on an 11,000-token sample: F1 (round-74 one-glyph boundary F1), LEN (word-length
distribution), TTR, HAP, H2IN (round-74 h2_in), EDGE (positional lock-in), SLOT (held-out slot-
template fit).  Own-shuffle nulls (units permuted inside words, 30 seeds) for F1, H2IN, EDGE, SLOT.
Voynich own-half calibration (30 random page splits; Currier A/B; first/second half).
-> results79/profile.json
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, random, pathlib, collections, itertools, time
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts74"))
sys.path.insert(0, str(BASE / "scripts23"))
import common74 as C74  # noqa: E402
M = C74.M
L = C74.L

RES = BASE / "results79"
RES.mkdir(exist_ok=True)
COR = BASE / "data79" / "corpora"
N = 11000
NULL_SEEDS = list(range(7901, 7931))
SPLIT_SEEDS = list(range(7931, 7961))
K_SLOTS = 8
TOP_UNITS = 40
EDGE_NMIN = 50
EDGE_THR = 0.70
LEN_BINS = 13          # 1..12, 13+
LANGS = ["pinyin_bible_num", "pinyin_bible_marks", "pinyin_bible_plain", "pinyin_classical_num", "jyutping_bible",
         "viet_tone", "viet_marks", "viet_plain", "thai_rtgs", "burmese_rom",
         "yoruba_tone", "yoruba_plain", "ewe", "turkish", "finnish", "latin_bede", "japanese_mora"]


# ------------------------------------------------------------------ measures
def len_dist(words):
    c = np.zeros(LEN_BINS)
    for w in words:
        c[min(len(w), LEN_BINS) - 1] += 1
    return (c / c.sum()).tolist()


def edge(words):
    n = collections.Counter()
    ini = collections.Counter()
    fin = collections.Counter()
    for w in words:
        if len(w) < 2:
            continue
        for u in w:
            n[u] += 1
        ini[w[0]] += 1
        fin[w[-1]] += 1
    elig = [u for u in n if n[u] >= EDGE_NMIN]
    locked = [u for u in elig if ini[u] / n[u] >= EDGE_THR or fin[u] / n[u] >= EDGE_THR]
    tot = sum(n[u] for u in elig)
    return {"edge": len(locked) / len(elig) if elig else float("nan"),
            "edge_tok": sum(n[u] for u in locked) / tot if tot else float("nan"),
            "n_elig": len(elig), "locked": sorted(locked)}


def _encode(words, rmap):
    cnt = collections.Counter(tuple(rmap.get(u, TOP_UNITS) for u in w) for w in words)
    types = list(cnt)
    ml = max(len(t) for t in types)
    A = np.full((len(types), ml), -1, dtype=np.int64)
    for i, t in enumerate(types):
        A[i, :len(t)] = t
    lens = np.array([len(t) for t in types])
    w = np.array([cnt[t] for t in types], dtype=float)
    return A, lens, w


def _fit(A, lens, S1, S2):
    n, ml = A.shape
    prev = np.full(n, -1)
    ok = np.ones(n, dtype=bool)
    for j in range(ml):
        act = j < lens
        u = np.where(act, A[:, j], 0)
        lo = np.minimum(S1[u], S2[u])
        hi = np.maximum(S1[u], S2[u])
        ch = np.where(lo > prev, lo, np.where(hi > prev, hi, K_SLOTS))
        ok &= ~act | (ch < K_SLOTS)
        prev = np.where(act, ch, prev)
    return ok


def slot_fit(words):
    half = len(words) // 2
    fit_w, ev_w = words[:half], words[half:]
    c = collections.Counter(u for w in fit_w for u in w)
    order = [u for u, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))]
    rmap = {u: i for i, u in enumerate(order[:TOP_UNITS])}
    nu = TOP_UNITS + 1
    # initial slots from mean relative position
    pos = collections.defaultdict(list)
    for w in fit_w:
        if len(w) >= 2:
            for i, u in enumerate(w):
                pos[rmap.get(u, TOP_UNITS)].append(i / (len(w) - 1))
    S1 = np.array([int(round((K_SLOTS - 1) * np.mean(pos[u]))) if pos[u] else 3 for u in range(nu)])
    S2 = S1.copy()
    A, lens, wt = _encode(fit_w, rmap)
    present = sorted({int(x) for x in A[A >= 0]}, key=lambda u: -wt[(A == u).any(1)].sum())
    options = [(s, s) for s in range(K_SLOTS)] + list(itertools.combinations(range(K_SLOTS), 2))
    contains = {u: np.where((A == u).any(1))[0] for u in present}
    for sweep in range(3):
        changed = False
        for u in present:
            idx = contains[u]
            sa, la, wa = A[idx], lens[idx], wt[idx]
            cur = (S1[u], S2[u])
            best, best_v = cur, float((_fit(sa, la, S1, S2) * wa).sum())
            for o in options:
                if o == cur:
                    continue
                S1[u], S2[u] = o
                v = float((_fit(sa, la, S1, S2) * wa).sum())
                if v > best_v + 1e-12:
                    best, best_v = o, v
            S1[u], S2[u] = best
            if best != cur:
                changed = True
        if not changed:
            break
    fit_cov = float((_fit(A, lens, S1, S2) * wt).sum() / wt.sum())
    A2, l2, w2 = _encode(ev_w, rmap)
    ev_cov = float((_fit(A2, l2, S1, S2) * w2).sum() / w2.sum())
    return ev_cov, fit_cov


def profile(words, full=True):
    words = [list(w) for w in words[:N]]
    assert len(words) == N, len(words)
    out = {"F1": C74.f1_summary(words)["f1"], "H2IN": C74.h2_in(words)}
    e = edge(words)
    out["EDGE"], out["edge_tok"], out["edge_locked"] = e["edge"], e["edge_tok"], e["locked"]
    out["SLOT"], out["slot_fithalf"] = slot_fit(words)
    if full:
        cnt = collections.Counter(tuple(w) for w in words)
        out["LEN"] = len_dist(words)
        out["mean_len"] = float(np.mean([len(w) for w in words]))
        out["TTR"] = len(cnt) / N
        out["HAP"] = sum(1 for v in cnt.values() if v == 1) / N
        out["inventory"] = len({u for w in words for u in w})
    return out


def null_block(words):
    words = words[:N]
    vals = [profile(C74.glyph_shuffle(words, s), full=False) for s in NULL_SEEDS]
    return [{k: v[k] for k in ("F1", "H2IN", "EDGE", "SLOT", "edge_tok")} for v in vals]


def job(arg):
    name, words, with_null = arg
    t = time.time()
    r = {"profile": profile(words)}
    if with_null:
        r["null"] = null_block(words)
        r["null_summary"] = {m: C74.null_summary(r["profile"][m], [x[m] for x in r["null"]])
                             for m in ("F1", "H2IN", "EDGE", "SLOT")}
    print(f"{name}: {time.time() - t:.0f}s F1 {r['profile']['F1']:.3f} SLOT {r['profile']['SLOT']:.3f}", flush=True)
    return name, r


# ------------------------------------------------------------------ corpora and controls
def substitution(words, seed):
    alpha = sorted({u for w in words for u in w})
    perm = [f"s{i}" for i in range(len(alpha))]
    random.Random(seed).shuffle(perm)
    key = dict(zip(alpha, perm))
    return [[key[u] for u in w] for w in words]


def verbose(words, seed, nsym=10):
    rng = random.Random(seed)
    alpha = sorted({u for w in words for u in w})
    used, key = set(), {}
    for u in alpha:
        while True:
            code = tuple(f"v{rng.randrange(nsym)}" for _ in range(rng.randint(1, 3)))
            if code not in used:
                used.add(code)
                key[u] = list(code)
                break
    return [[x for u in w for x in key[u]] for w in words]


def voynich_parts():
    vt = M.voynich_tokens()
    words = [t["u"] for t in vt]
    pages = []
    for t in vt:
        if not pages or pages[-1] != t["pg"]:
            if t["pg"] not in pages:
                pages.append(t["pg"])
    parts = {"V_A": [t["u"] for t in vt if t.get("cu") == "A"][:N],
             "V_B": [t["u"] for t in vt if t.get("cu") == "B"][:N],
             "V_first": words[:len(words) // 2][:N], "V_second": words[len(words) // 2:][:N]}
    splits = []
    for s in SPLIT_SEEDS:
        pg = pages[:]
        random.Random(s).shuffle(pg)
        h1 = set(pg[:len(pg) // 2])
        a = [t["u"] for t in vt if t["pg"] in h1]
        b = [t["u"] for t in vt if t["pg"] not in h1]
        splits.append((len(a), len(b)))
        parts[f"V_s{s}a"] = a[:N]
        parts[f"V_s{s}b"] = b[:N]
    return vt, words, parts, splits


def main():
    vt, vwords, parts, splits = voynich_parts()
    corp = {n: json.load(open(COR / f"{n}.json")) for n in LANGS}
    shuf = [t["u"] for t in L.shuffle_tokens(vt, "within_page", 7972)]
    from sf23.nulls import timm_tokens
    timm = [list(t["u"]) for t in timm_tokens(vt, 8)]
    controls = {"voynich": vwords, "voynich_shuffled": shuf, "timm": timm,
                "pinyin_sub": substitution(corp["pinyin_bible_num"][:N], 7970),
                "pinyin_verbose": verbose(corp["pinyin_bible_num"][:N], 7971)}
    jobs = [(n, corp[n], True) for n in LANGS] + [(n, w, True) for n, w in controls.items()]
    jobs += [(n, w, False) for n, w in parts.items()]
    out = {"N": N, "split_sizes": splits, "langs": LANGS, "controls": list(controls), "parts": list(parts),
           "corpora": {}}
    with Pool(2) as pool:
        for name, r in pool.imap_unordered(job, jobs):
            out["corpora"][name] = r
    C74.jdump(out, RES / "profile.json")


if __name__ == "__main__":
    main()
