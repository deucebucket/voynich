"""Round 15d glue.  Builds on scripts15c/w15c.py (imported): same Voynich 10b skeleton truncated to 34,873,
same features (F8 weight 0), same nulls (30 seeds), same layout rule (words laid on a seeded shuffled
Voynich page/line skeleton).  Adds the mixture jobs.  Results go to results15d/ only."""
import json
import pathlib
import sys
import zlib

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts15c"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15c as C  # noqa: E402
import mix15d as M  # noqa: E402
from world.transforms import TRANSFORMS  # noqa: E402
import numpy as np  # noqa: E402
from world import rank as K  # noqa: E402

W, WL, L = C.W, C.WL, C.L
R15D = BASE / "results15d"
R15D.mkdir(exist_ok=True)
N = W.FULL_N                         # 34,873
TRANS = ("none", "alpha", "mark_edge")

# variant id -> (grain, parameter, reversed?)   p = share of the first-named (matrix/major) language
VARIANTS = {
    "seg50": ("seg", 0.5), "seg70": ("seg", 0.7),
    "word50": ("word", 0.5), "word70": ("word", 0.7),
    "matrix30": ("matrix", 0.3), "matrix50": ("matrix", 0.5),
    "fused30": ("fused", 0.3), "fused50": ("fused", 0.5), "fused100": ("fused", 1.0),
}
PAIRS_FWD = [  # (A = matrix/major, B)
    ("latin_caesar", "nahuatl_axolotl"), ("greek_herodotus", "nahuatl_axolotl"), ("italian_prose", "nahuatl_axolotl"),
    ("latin_caesar", "quechua_wikipedia"), ("latin_caesar", "greek_herodotus"), ("chinese_classical", "latin_caesar"),
    ("latin_caesar", "nahuatl_huasteca_central_ot"), ("latin_caesar", "quechua_huallaga_ot"),
    ("greek_herodotus", "nahuatl_huasteca_central_ot"), ("greek_herodotus", "quechua_huallaga_ot"),
    ("chinese_classical", "greek_herodotus"), ("chinese_classical", "nahuatl_huasteca_central_ot"),
    ("chinese_classical", "quechua_huallaga_ot"), ("nahuatl_huasteca_central_ot", "quechua_huallaga_ot"),
]
PAIRS_REV = [("nahuatl_axolotl", "latin_caesar"), ("nahuatl_axolotl", "greek_herodotus"),
             ("quechua_huallaga_ot", "latin_caesar"), ("latin_caesar", "chinese_classical")]
CONTROL_PAIRS = [("latin_caesar", "latin_bede")]      # same-language mixture: must stay Latin-like
CONTROL_VARIANTS = ("seg50", "word50", "matrix30", "fused50")
PARENTS = sorted({x for p in PAIRS_FWD + PAIRS_REV + CONTROL_PAIRS for x in p})


def mixid(a, b, variant):
    return f"{a}+{b}|{variant}"


def build_mix(mid):
    pair, variant = mid.split("|")
    a, b = pair.split("+")
    grain, param = VARIANTS[variant]
    seed = 15400 + zlib.crc32(mid.encode()) % 100000
    A = WL._words(a)
    Bw = WL._words(b)
    return M.build(grain, A, Bw, param, N, seed)


def tokens_mix(mid, transform):
    """Mixture word list -> transform -> layout on the seeded shuffled Voynich skeleton (certified path)."""
    words, info = build_mix(mid)
    if transform != "none":
        words = TRANSFORMS[transform]([list(w) for w in words], __import__("random").Random(f"t15:{transform}:0"))
    recs = [{"w": "".join(u), "u": list(u)} for u in words[:N]]
    skel = L.shuffled_skeleton(WL._skel(), 16000 + zlib.crc32(mid.encode()) % 1000)
    return L.apply_skeleton(recs, skel)


def tokens_control(name, transform):
    """Post-hoc controls (156d): 'shuf:<parent>' = the parent's words in random global order; 'self:<parent>|<q>' = fused(parent, parent) at fraction q."""
    import random
    if name.startswith("shuf:"):
        words = [list(w) for w in WL._words(name[5:])[:N]]
        random.Random(zlib.crc32(name.encode())).shuffle(words)
    elif name.startswith("selfw:"):
        p, var = name[6:].split("|")
        full = WL._words(p)
        half = min(len(full) // 2, 29000)
        grain, param = VARIANTS[var]
        words, _ = M.build(grain, full[:half], full[half:2 * half], param, N, 15400 + zlib.crc32(name.encode()) % 100000)
    else:
        p, q = name[5:].split("|")
        words, _ = M.build("fused", WL._words(p), WL._words(p), float(q), N, 15400 + zlib.crc32(name.encode()) % 100000)
    if transform != "none":
        words = TRANSFORMS[transform]([list(w) for w in words], random.Random(f"t15:{transform}:0"))
    recs = [{"w": "".join(u), "u": list(u)} for u in words[:N]]
    skel = L.shuffled_skeleton(WL._skel(), 16000 + zlib.crc32(name.encode()) % 1000)
    return L.apply_skeleton(recs, skel)


def tokens_job(job):
    name, transform, kind = job
    if name.startswith(("shuf:", "self:", "selfw:")):
        return tokens_control(name, transform)
    if "|" in name:
        return tokens_mix(name, transform)
    return C.tokens_for(name, transform, "full")


def all_variant_jobs():
    """list of (mixid, transform)"""
    jobs = []
    for a, b in PAIRS_FWD:
        for v in VARIANTS:
            jobs += [(mixid(a, b, v), t) for t in TRANS]
    for a, b in PAIRS_REV:
        for v in VARIANTS:
            if v in ("seg50", "word50"):
                continue                              # symmetric at 50/50: the reverse order is the same draw type
            jobs += [(mixid(a, b, v), t) for t in TRANS]
    for a, b in CONTROL_PAIRS:
        for v in CONTROL_VARIANTS:
            jobs += [(mixid(a, b, v), "none")]
    return jobs


def reference():
    """Certified 15c numbers: scale, tau, pool vectors, Voynich vector, merged trans stage."""
    R = json.load(open(C.R15C / "ranking.json"))
    f = R["full"]
    s = np.array([f["scale"][x] for x in W.FEATURES])
    full, trans = C.merged_stage("full"), C.merged_stage("trans")
    V = K.vec(full[("voynich", "none", "full")]["features"])
    pool = {n: K.vec(r["features"]) for (n, t, k), r in full.items() if t == "none" and n != "voynich"}
    pair_vecs = {f"{n}+{t}": K.vec(r["features"]) for (n, t, k), r in trans.items()}
    return {"tau": f["tau"], "tau_15b": f["tau_15b_scale"], "s": s, "V": V, "pool": pool, "pairs": pair_vecs}
