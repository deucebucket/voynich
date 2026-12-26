#!/usr/bin/env python3
"""Round 44b shared code (prereg scripts44b/PREREG44b_TRANSFER_RETEST.md).

Reuses the round-44 model, training, evaluation, tokenizer and corpus helpers from
scripts44/lm44.py unchanged (same model class), and adds: the 44b corpora (fresh seeds, a
content-disjoint encrypted-Nahuatl target, German and Czech sources) and the 44b split (one
fixed held-out test set per target, the same for every seed).

CPU only (CUDA hidden in lm44 before torch is imported).  Nothing here calls a server.
"""
import json
import pathlib
import random
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts44"))
import lm44 as M  # noqa: E402

RES = BASE / "results44b"
CACHE = RES / "cache"           # not committed (rebuildable)

SEEDS = list(range(11, 31))     # 20 fresh seeds (round 44 used 1..10)
PRE_STEPS = 600                 # as round 44 (D6 there)
FT_STEPS = 300                  # round 44: 100
FT_EVERY = 50
FT_WARMUP = 30

SOURCES = dict(M.SOURCES)
SOURCES["german"] = ("pool:german_luther", "Germanic")
SOURCES["czech"] = ("pool:czech_kralice", "West Slavic")
R44_SOURCES = list(M.SOURCES)   # the 8 round-44 sources
LEADS = ["latin", "nahuatl"]

RANK_TARGETS = ["voynich", "noise", "timm", "enc_latin", "enc_nahuatl"]
GATE_TARGETS = ["enc_latin", "enc_nahuatl"]          # reinit stage 1
REINIT_STAGE2 = ["voynich", "noise", "timm"]         # only if the reinit gate passes
TRUE_SOURCE = {"enc_latin": "latin", "enc_nahuatl": "nahuatl"}

NBLK = 40
TEST_BLOCKS = list(range(2, NBLK, 4))                # 2, 6, ..., 38: fixed 25% held out
N_FT, N_VAL = 6, 2

NOISE_SEED = 4402
TIMM_SEED = 9
ENC_KEY_SEED = 2


def build_all():
    """Every 44b corpus as {name: [[unit, ...], ...]}; cached in results44b/cache/."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "corpora44b.json"
    if f.exists():
        return json.load(open(f))
    vt = M.voynich_tokens()
    vw = [t["u"] for t in vt]
    nu = sum(len(w) for w in vw)
    sys.path.insert(0, str(BASE / "scripts23"))
    from sf23.nulls import timm_tokens
    C = {"voynich": vw,
         "noise": M.noise_words(vw, NOISE_SEED),
         "timm": [list(t["u"]) for t in timm_tokens(vt, TIMM_SEED)]}
    C["enc_latin"] = M.encipher(M.size_match(M._load_words("full:latin_bede"), nu), ENC_KEY_SEED)
    g = M._load_words("pool:nahuatl_guerrero_nt")
    # second half of the Guerrero NT: no verse overlap with the first U_v units of the
    # nahuatl source (nahuatl_nt starts at the same verses as nahuatl_guerrero_nt)
    C["enc_nahuatl"] = M.encipher(M.size_match(g[len(g) // 2:], nu), ENC_KEY_SEED)
    for name, (src, _) in SOURCES.items():
        C["src_" + name] = M.size_match(M._load_words(src), nu)
    tmp = f.with_suffix(".tmp")
    json.dump(C, open(tmp, "w"))
    tmp.replace(f)
    json.dump({"voynich_units": nu, "words": {k: len(v) for k, v in C.items()},
               "units": {k: sum(len(w) for w in v) for k, v in C.items()}},
              open(CACHE / "meta44b.json", "w"), indent=1)
    return C


def split44b(words, seed):
    """40 contiguous word blocks; test = the fixed blocks 2, 6, ..., 38 (same for every seed);
    from the other 30 blocks a seeded permutation gives 6 fine-tune and 2 validation blocks.
    Rank map from the whole text, as in round 44."""
    rmap = M.rank_map(words)
    bl = M.blocks(words, NBLK)
    rest = [i for i in range(NBLK) if i not in TEST_BLOCKS]
    random.Random(44000 + seed).shuffle(rest)
    take = lambda ix: [w for i in sorted(ix) for w in bl[i]]
    return (M.to_stream(take(rest[:N_FT]), rmap), M.to_stream(take(rest[N_FT:N_FT + N_VAL]), rmap),
            M.to_stream(take(TEST_BLOCKS), rmap))


def ckpt(src, s):
    return CACHE / "pre" / ("%s_s%d.pt" % (src, s))
