"""Round 25 shared code: muting transforms, planted linkers, random-deletion nulls, the
battery (round 15b, imported unchanged), core statistics (vstats / lib10, imported) and the
job list for every stage.  See scripts25/PREREG25_SYMBOL_MUTING.md and the Deviations
section of scripts25/REPORT25_SYMBOL_MUTING.md.

Texts (all 34,873 tokens before muting, on the corpus-10b Voynich skeleton)
  voynich    lib10 voynich_running 10b, first 34,873 tokens (the round-15b battery text)
  shuffled   voynich shuffled within each page (lib10.shuffle_tokens, seed 20261117)
  fake       Timm-style self-citation generator on the voynich skeleton (scripts23/sf23/nulls.py,
             seed 8, the round-1 seed)
  latin_bede, italian_dante   round-15b tokens_for(name, 'none', 'full')  (identical to the pool's)
  english    UD English-EWT train, word forms lowercased, letters a-z kept, first 34,873 words,
             laid on the round-15b skeleton with seed 15999

Muting modes (prereg): M1 delete; M2 delete mid-word only; M3 split (remove, cut the word there,
empty sides dropped); M4 delete word-initial or word-final copies only.
"""
import collections
import functools
import importlib.util
import json
import math
import pathlib
import random
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts15b"))
sys.path.insert(0, str(BASE / "scripts"))
import w15b as W  # noqa: E402  (sets OMP threads = 1, patches world.layout to the 10b text)
from world import rank as K  # noqa: E402
from vstats import bigram_conditional_entropy, word_length_distribution  # noqa: E402

L = W.L
R25 = BASE / "results25"
RAW = R25 / "raw"
RAW.mkdir(parents=True, exist_ok=True)

_spec = importlib.util.spec_from_file_location("sf23_nulls", BASE / "scripts23" / "sf23" / "nulls.py")
_nulls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_nulls)
timm_tokens = _nulls.timm_tokens

MODES = ("M1", "M2", "M3", "M4")
MIN_TOKENS = 100            # prereg: every glyph type with >= 100 tokens is muted on its own
POOL = "POOL"               # rarer glyphs muted as one group
Q_ALONE = "Q_ALONE"         # qo -> o (the q stroke removed from the qo unit)
PLANT = "#"                 # pseudo-glyph for the positive control
N_SEEDS = 30
N_SEEDS_CTRL = 10           # random-deletion null on shuffled/fake (deviation, compute)
CONTROL_LANGS = ("latin_bede", "italian_dante", "english")
OWN_CORPUS = {"latin_bede": "latin_bede", "italian_dante": "italian_dante"}   # excluded from the pool for D_near
PLANT_KINDS = {"mid": ("M1", "M2"), "edge": ("M1", "M4"), "join": ("M3",)}
CORE = ("H_word_cond", "H_glyph_cond", "wl_mean", "wl_sd", "zipf_slope", "heaps_exp", "rep_line")


# ----------------------------------------------------------------------------- texts
def _english():
    words = []
    for line in open(BASE / "data11" / "raw" / "UD_English-EWT" / "en_ewt-ud-train.conllu", encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        c = line.split("\t")
        if "-" in c[0] or "." in c[0]:
            continue
        w = "".join(ch for ch in c[1].lower() if "a" <= ch <= "z")
        if w:
            words.append(w)
        if len(words) >= W.FULL_N:
            break
    recs = [{"w": w, "u": list(w)} for w in words]
    return L.apply_skeleton(recs, L.shuffled_skeleton(W.WL._skel(), 15999))


@functools.lru_cache(maxsize=None)
def base_text(name):
    if name == "voynich":
        return W.voynich10b()
    if name == "shuffled":
        return L.shuffle_tokens(W.voynich10b(), "within_page", 20261117)
    if name == "fake":
        return timm_tokens(W.voynich10b(), 8)
    if name == "english":
        return _english()
    if name in ("latin_bede", "italian_dante"):
        return W.tokens_for(name, "none", "full")
    raise ValueError(name)


def inventory(name):
    """(singles, pooled): unit types with >= 100 tokens, and the set of rarer units."""
    c = collections.Counter(u for t in base_text(name) for u in t["u"])
    singles = sorted((g for g, n in c.items() if n >= MIN_TOKENS), key=lambda g: -c[g])
    pooled = sorted(g for g, n in c.items() if n < MIN_TOKENS)
    return singles, pooled, c


def targets(name):
    singles, pooled, _ = inventory(name)
    out = list(singles)
    if pooled:
        out.append(POOL)
    if "qo" in singles:
        out.append(Q_ALONE)
    return out


# ----------------------------------------------------------------------------- rebuild
_META = ("pg", "ln", "cu", "hd", "se")


def rebuild(tokens, parts):
    """parts[i] = list of unit lists that replace token i (0, 1 or more words).  Page and line
    stay with the source token; li/lf are recomputed; a dropped token passes its brk/pi on to
    the next surviving token; extra words made by a split get brk=False, pi=False."""
    out, cb, cp = [], False, False
    for t, ps in zip(tokens, parts):
        if not ps:
            cb |= bool(t.get("brk"))
            cp |= bool(t.get("pi"))
            continue
        for j, u in enumerate(ps):
            nt = {k: t.get(k) for k in _META}
            nt["u"], nt["w"] = list(u), "".join(u)
            nt["brk"] = (bool(t.get("brk")) or cb) if j == 0 else False
            nt["pi"] = (bool(t.get("pi")) or cp) if j == 0 else False
            out.append(nt)
        cb = cp = False
    n = len(out)
    for i, t in enumerate(out):
        t["li"] = i == 0 or out[i - 1]["ln"] != t["ln"]
        t["lf"] = i == n - 1 or out[i + 1]["ln"] != t["ln"]
    return out


def eligible(u, i, mode):
    n = len(u)
    if mode in ("M1", "M3"):
        return True
    if mode == "M2":
        return 0 < i < n - 1
    if mode == "M4":
        return i == 0 or i == n - 1
    raise ValueError(mode)


def apply_positions(tokens, pos, mode, rep):
    """pos: {token index: set of unit indices}; rep(unit) -> replacement unit list ([] = delete).
    M3 cuts the word at each position (the replacement starts the right-hand part)."""
    parts = []
    for ti, t in enumerate(tokens):
        u, ks = t["u"], pos.get(ti)
        if not ks:
            parts.append([u])
            continue
        if mode == "M3":
            ps, cur = [], []
            for i, x in enumerate(u):
                if i in ks:
                    ps.append(cur)
                    cur = list(rep(x))
                else:
                    cur.append(x)
            ps.append(cur)
            parts.append([p for p in ps if p])
        else:
            nu = []
            for i, x in enumerate(u):
                nu.extend(rep(x) if i in ks else [x])
            parts.append([nu] if nu else [])
    return rebuild(tokens, parts)


def target_pred(name, target):
    if target == POOL:
        pooled = set(inventory(name)[1])
        return lambda x: x in pooled
    if target == Q_ALONE:
        return lambda x: x == "qo"
    return lambda x: x == target


def target_rep(target):
    return (lambda x: ["o"]) if target == Q_ALONE else (lambda x: [])


def target_positions(tokens, pred, mode):
    pos = {}
    for ti, t in enumerate(tokens):
        u = t["u"]
        ks = {i for i, x in enumerate(u) if pred(x) and eligible(u, i, mode)}
        if ks:
            pos[ti] = ks
    return pos


def count_positions(pos):
    return sum(len(v) for v in pos.values())


def mute(name, target, mode, tokens=None):
    toks = base_text(name) if tokens is None else tokens
    pos = target_positions(toks, target_pred(name, target), mode)
    return apply_positions(toks, pos, mode, target_rep(target)), count_positions(pos)


def random_positions(tokens, mode, n, seed):
    cand = [(ti, i) for ti, t in enumerate(tokens) for i in range(len(t["u"])) if eligible(t["u"], i, mode)]
    rng = random.Random(seed)
    pick = rng.sample(cand, min(n, len(cand)))
    pos = collections.defaultdict(set)
    for ti, i in pick:
        pos[ti].add(i)
    return dict(pos)


def random_delete(name, mode, n, seed, rep="del"):
    toks = base_text(name)
    pos = random_positions(toks, mode, n, seed)
    r = (lambda x: ["o"]) if rep == "o" else (lambda x: [])
    return apply_positions(toks, pos, mode, r)


# ----------------------------------------------------------------------------- positive control
def plant(name, kind, n, seed):
    """Insert the pseudo-glyph '#' n times: kind 'mid' between two letters of a word, 'edge' at
    the start or end of a word, 'join' in place of the space between two words of the same line
    (no brk).  Returns (tokens, n actually planted)."""
    toks = base_text(name)
    rng = random.Random(f"plant:{name}:{kind}:{n}:{seed}")
    if kind in ("mid", "edge"):
        if kind == "mid":
            cand = [(ti, k) for ti, t in enumerate(toks) for k in range(1, len(t["u"]))]
        else:
            cand = [(ti, k) for ti, t in enumerate(toks) for k in (0, len(t["u"]))]
        pick = rng.sample(cand, min(n, len(cand)))
        at = collections.defaultdict(set)
        for ti, k in pick:
            at[ti].add(k)
        parts = []
        for ti, t in enumerate(toks):
            ks = at.get(ti)
            if not ks:
                parts.append([t["u"]])
                continue
            u = t["u"]
            nu = []
            for k in range(len(u) + 1):
                if k in ks:
                    nu.append(PLANT)
                if k < len(u):
                    nu.append(u[k])
            parts.append([nu])
        return rebuild(toks, parts), len(pick)
    if kind == "join":
        cand = [i for i in range(1, len(toks)) if toks[i]["ln"] == toks[i - 1]["ln"] and not toks[i].get("brk")]
        pick = set(rng.sample(cand, min(n, len(cand))))
        out = []
        for i, t in enumerate(toks):
            if i in pick:
                prev = out[-1]
                prev["u"] = prev["u"] + [PLANT] + list(t["u"])
                prev["w"] = "".join(prev["u"])
            else:
                nt = dict(t)
                nt["u"] = list(t["u"])
                out.append(nt)
        m = len(out)
        for i, t in enumerate(out):
            t["li"] = i == 0 or out[i - 1]["ln"] != t["ln"]
            t["lf"] = i == m - 1 or out[i + 1]["ln"] != t["ln"]
        return out, len(pick)
    raise ValueError(kind)


def plant_levels():
    """Planting rates (share of glyph tokens) = Voynich frequencies of the muted glyph classes
    (29 single glyphs + the pooled group) at the 10th, 50th and 90th percentile."""
    singles, pooled, c = inventory("voynich")
    tot = sum(c.values())
    counts = [c[g] for g in singles] + [sum(c[g] for g in pooled)]
    return {lvl: float(np.percentile(counts, q)) / tot for lvl, q in (("low", 10), ("median", 50), ("high", 90))}


def n_units(name):
    return sum(len(t["u"]) for t in base_text(name))


# ----------------------------------------------------------------------------- exploratory
def merge_pairs(tokens, pairs):
    """Merge adjacent unit pairs (a, b) into one unit 'ab' (left to right, no overlap)."""
    pairs = set(pairs)
    parts, n = [], 0
    for t in tokens:
        u, nu, i = t["u"], [], 0
        while i < len(u):
            if i + 1 < len(u) and (u[i], u[i + 1]) in pairs:
                nu.append(u[i] + u[i + 1])
                i += 2
                n += 1
            else:
                nu.append(u[i])
                i += 1
        parts.append([nu])
    return rebuild(tokens, parts), n


def random_merge(tokens, n, seed):
    """Null for merge_pairs: n random within-word adjacent pairs merged (non-overlapping)."""
    rng = random.Random(seed)
    cand = [(ti, i) for ti, t in enumerate(tokens) for i in range(len(t["u"]) - 1)]
    rng.shuffle(cand)
    taken, used = collections.defaultdict(set), set()
    k = 0
    for ti, i in cand:
        if k >= n:
            break
        if (ti, i) in used or (ti, i + 1) in used:
            continue
        used |= {(ti, i), (ti, i + 1)}
        taken[ti].add(i)
        k += 1
    parts = []
    for ti, t in enumerate(tokens):
        u, ks, nu, i = t["u"], taken.get(ti, set()), [], 0
        while i < len(u):
            if i in ks:
                nu.append(u[i] + "+" + u[i + 1])
                i += 2
            else:
                nu.append(u[i])
                i += 1
        parts.append([nu])
    return rebuild(tokens, parts)


def replace_pf(tokens):
    """p -> t and f -> k in the EVA word string, re-tokenized with the 10b tokenizer
    (so pch -> tch, cph -> cth, cfh -> ckh, fch -> k + ch).  Returns (tokens, n_t, n_k)."""
    parts, nt, nk = [], 0, 0
    for t in tokens:
        u = t["u"]
        if any(("p" in x or "f" in x) and not x.startswith("@") for x in u):
            nu = []
            for x in u:
                if x.startswith("@") or x == "'":
                    nu.append(x)
                    continue
                nt += x.count("p")
                nk += x.count("f")
                nu.extend(L.tokenize(x.replace("p", "t").replace("f", "k"), "10b"))
            parts.append([nu])
        else:
            parts.append([u])
    return rebuild(tokens, parts), nt, nk


def random_replace(tokens, n_t, n_k, seed):
    """Null for replace_pf: n_t + n_k random glyph tokens (not already t/k) replaced by t / k."""
    rng = random.Random(seed)
    cand = [(ti, i) for ti, t in enumerate(tokens) for i, x in enumerate(t["u"]) if x not in ("t", "k")]
    pick = rng.sample(cand, n_t + n_k)
    newu = {}
    for j, (ti, i) in enumerate(pick):
        newu.setdefault(ti, {})[i] = "t" if j < n_t else "k"
    parts = []
    for ti, t in enumerate(tokens):
        m = newu.get(ti)
        parts.append([[m.get(i, x) for i, x in enumerate(t["u"])] if m else t["u"]])
    return rebuild(tokens, parts)


# ----------------------------------------------------------------------------- measures
def zipf_slope(words, top=100):
    f = np.array(sorted(collections.Counter(words).values(), reverse=True)[:top], float)
    r = np.arange(1, len(f) + 1, dtype=float)
    return float(np.polyfit(np.log(r), np.log(f), 1)[0])


def heaps_exp(words, step=1000):
    seen, xs, ys = set(), [], []
    for i, w in enumerate(words, 1):
        seen.add(w)
        if i % step == 0:
            xs.append(math.log(i))
            ys.append(math.log(len(seen)))
    return float(np.polyfit(xs, ys, 1)[0])


def core_stats(tokens):
    words = [t["w"] for t in tokens]
    wld = word_length_distribution([t["u"] for t in tokens])
    n = sum(wld.values())
    mean = sum(k * v for k, v in wld.items()) / n
    sd = math.sqrt(sum(v * (k - mean) ** 2 for k, v in wld.items()) / n)
    return {"H_word_cond": bigram_conditional_entropy(words),
            "H_glyph_cond": bigram_conditional_entropy(L.unit_stream(tokens)),
            "wl_mean": mean, "wl_sd": sd, "zipf_slope": zipf_slope(words), "heaps_exp": heaps_exp(words),
            "rep_line": L.adjacent_identical_rate(tokens, within="line")}


@functools.lru_cache(maxsize=None)
def pool():
    """Round-15b full-size pool: base-language feature vectors, scale s, F8-off weights, tau."""
    man = W.load_manifest()
    full = K.load_stage("full")
    base = [n for n, m in man.items() if not m["variant_of"]]
    fb = {n: K.vec(full[(n, "none", "full")]["features"]) for n in base if (n, "none", "full") in full}
    s = K.scale(list(fb.values()))
    tau = json.load(open(W.R15B / "ranking.json"))["full"]["tau"]
    return fb, s, W.W8, tau, K.vec(full[("voynich", "none", "full")]["features"])


def dist(a, b):
    fb, s, w, _, _ = pool()
    return K.dist(np.asarray(a, float), np.asarray(b, float), s, w)


def d_near(vec, exclude=()):
    fb, s, w, _, _ = pool()
    best = min(((K.dist(np.asarray(vec, float), v, s, w), n) for n, v in fb.items() if n not in exclude))
    return best[0], best[1]


def vec_of(features):
    return K.vec(features)


# ----------------------------------------------------------------------------- jobs
def build(spec):
    op, b = spec["op"], spec["base"]
    if op == "none":
        return base_text(b)
    if op == "mute":
        return mute(b, spec["target"], spec["mode"])[0]
    if op == "rnd":
        return random_delete(b, spec["mode"], spec["n"], spec["seed"], spec.get("rep", "del"))
    if op == "plant":
        return plant(b, spec["kind"], spec["n"], spec["seed"])[0]
    if op == "plantmute":
        toks = plant(b, spec["kind"], spec["n"], spec["seed"])[0]
        return mute(b, spec["target"], spec["mode"], tokens=toks)[0]
    if op == "merge":
        return merge_pairs(base_text(b), [tuple(p) for p in spec["pairs"]])[0]
    if op == "rndmerge":
        return random_merge(base_text(b), spec["n"], spec["seed"])
    if op == "replace_pf":
        return replace_pf(base_text(b))[0]
    if op == "rndrep":
        return random_replace(base_text(b), spec["n_t"], spec["n_k"], spec["seed"])
    raise ValueError(op)


def job_id(spec):
    return "|".join(f"{k}={spec[k]}" for k in sorted(spec))


def mute_jobs(name, modes=MODES):
    out = []
    for tg in targets(name):
        for m in modes:
            _, n = mute(name, tg, m)
            if n:
                out.append({"op": "mute", "base": name, "target": tg, "mode": m})
    return out


def null_jobs(name, n_seeds):
    out = []
    for tg in targets(name):
        for m in MODES:
            _, n = mute(name, tg, m)
            if not n:
                continue
            for k in range(n_seeds):
                sp = {"op": "rnd", "base": name, "mode": m, "n": n, "seed": f"rnd:{name}:{tg}:{m}:{k}", "for": tg}
                if tg == Q_ALONE:
                    sp["rep"] = "o"
                out.append(sp)
    return out


def merge_count():
    return merge_pairs(base_text("voynich"), [("d", "y"), ("d", "a")])[1]


def pf_counts():
    _, nt, nk = replace_pf(base_text("voynich"))
    return nt, nk


def jobs(stage):
    if stage == "clean":
        return [{"op": "none", "base": b} for b in ("voynich", "shuffled", "fake") + CONTROL_LANGS]
    if stage in ("pc", "pcval"):
        lv = plant_levels()
        out = []
        for b in CONTROL_LANGS:
            nu = n_units(b)
            for kind, modes in PLANT_KINDS.items():
                for lvl, rate in lv.items():
                    n = max(1, int(round(rate * nu)))
                    if stage == "pc":
                        out += [{"op": "plant", "base": b, "kind": kind, "n": n, "seed": s, "level": lvl} for s in range(N_SEEDS)]
                    elif lvl in ("low", "median"):
                        for tg in targets(b):
                            for m in modes:
                                out.append({"op": "plantmute", "base": b, "kind": kind, "n": n, "seed": 0,
                                            "level": lvl, "target": tg, "mode": m})
        return out
    if stage == "neg":
        return [j for b in CONTROL_LANGS for j in mute_jobs(b)]
    if stage == "null":
        return null_jobs("voynich", N_SEEDS)
    if stage == "ctrl":
        return [j for b in ("shuffled", "fake") for j in mute_jobs(b) + null_jobs(b, N_SEEDS_CTRL)]
    if stage == "voy":
        return mute_jobs("voynich")
    if stage == "expl":
        n = merge_count()
        nt, nk = pf_counts()
        out = [{"op": "merge", "base": "voynich", "pairs": [["d", "y"], ["d", "a"]]},
               {"op": "replace_pf", "base": "voynich"}]
        out += [{"op": "rndmerge", "base": "voynich", "n": n, "seed": f"rndmerge:{k}"} for k in range(N_SEEDS)]
        out += [{"op": "rndrep", "base": "voynich", "n_t": nt, "n_k": nk, "seed": f"rndrep:{k}"} for k in range(N_SEEDS)]
        return out
    raise ValueError(stage)


def run_job(spec):
    import time
    t0 = time.time()
    toks = build(spec)
    res = W.F.compute(toks)
    return {"id": job_id(spec), "spec": spec, "features": res["features"], "core": core_stats(toks),
            "n_tokens": len(toks), "n_units": sum(len(t["u"]) for t in toks), "seconds": round(time.time() - t0, 1)}


def load_stage(stage):
    p = RAW / f"{stage}.jsonl"
    out = {}
    if p.exists():
        for line in open(p):
            r = json.loads(line)
            if "features" in r:
                out[r["id"]] = r
    return out
