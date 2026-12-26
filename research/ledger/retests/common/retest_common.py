#!/usr/bin/env python3
"""Shared helpers for the ledger retests.

Everything statistical comes from scripts10/lib10.py (round 10 foundation).  This
module only adds:
  * loaders that put PUBLISHED external corpora into the lib10 token format
    (Timm & Schinner's generator output, Greshko's Naibbe ciphertext, the Gaskell &
    Bowern gibberish samples and their v101 / Takahashi-EVA Voynich files);
  * one extra null (same-line-position shuffle);
  * a small runner that evaluates a statistic against several nulls with >= 30 seeds.

The external files are read as plain text.  Nothing in ledger/sources is imported or
executed.  data/caesar.txt (English) is never touched.
"""
import multiprocessing
import pathlib
import random
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

SOURCES = BASE / "ledger" / "sources"
_NAIBBE = SOURCES / "naibbe_2025_github" / "greshko-naibbe-cipher-5145f52"
_GB = _NAIBBE / "figure_utils" / "gaskell_bowern_2022" / "data"
_TS = (SOURCES / "timm_schinner_generator_github" / "TorstenTimm-SelfCitationTextgenerator-a6ede22"
       / "executable" / "generate" / "generated_text.txt")

N_SEEDS = 30
SEED0 = 1000


# --------------------------------------------------------------------------
# token construction
# --------------------------------------------------------------------------

def make_tokens(pages, units_fn):
    """pages: list of pages, each a list of lines, each a list of word strings.
    Returns lib10-format tokens (brk always False: these files have no dropped loci)."""
    toks, ln = [], 0
    for pg, lines in enumerate(pages):
        first = True
        for words in lines:
            if not words:
                continue
            ln += 1
            for k, w in enumerate(words):
                toks.append({
                    "w": w, "u": units_fn(w), "pg": pg, "ln": ln,
                    "li": k == 0, "lf": k == len(words) - 1,
                    "pi": first and k == 0, "brk": False,
                    "cu": None, "hd": None, "se": None,
                })
            first = False
    return toks


def _chunk(lines, per_page):
    return [lines[i:i + per_page] for i in range(0, len(lines), per_page)]


def _blank_blocks(text_lines):
    """Split on blank lines -> list of blocks (lists of raw lines)."""
    blocks, cur = [], []
    for ln in text_lines:
        if ln.strip():
            cur.append(ln)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    return blocks


_AZ = re.compile(r"^[a-z]+$")


def load_timm_schinner():
    """Timm & Schinner's published generator output (10.8k tokens, 1200 lines, seed 19).
    Pages are 29 lines, as stated in the file's own property header."""
    lines = [l.split() for l in _TS.read_text().splitlines() if l.strip() and not l.startswith("#")]
    lines = [[w for w in ws if _AZ.match(w)] for ws in lines]
    return make_tokens(_chunk(lines, 29), L.tokenize)


def load_naibbe(which="nathist"):
    """Greshko's Naibbe ciphertext of Pliny's Natural History (34.8k tokens).  The file
    has no pages; lines are grouped 20 to a page (voynich_running averages 19.9)."""
    path = _NAIBBE / "encrypted" / "nathist_output_ciphertext.txt"
    lines = [[w for w in l.split() if _AZ.match(w)] for l in path.read_text().splitlines() if l.strip()]
    return make_tokens(_chunk(lines, 20), L.tokenize)


def load_gb_voynich(name):
    """Voynich files shipped with Gaskell & Bowern (2022): 'v101' (Glen Claston's
    transliteration, a different glyph carving) or 'eva_basic' (Takahashi).  Blank-line
    blocks are used as pages.  Words with the unreadable markers ! * ? are dropped and
    flagged with brk on the next token, as lib10 does."""
    fn = {"v101": "Voynichese - v101.txt", "eva_basic": "Voynichese - EVA Basic.txt"}[name]
    raw = (_GB / "voynichese" / fn).read_text(encoding="utf-8", errors="replace").splitlines()
    units = (lambda w: list(w)) if name == "v101" else L.tokenize
    bad = set("!*?%")
    toks, ln = [], 0
    for pg, block in enumerate(_blank_blocks(raw)):
        for raw_line in block:
            words = raw_line.split()
            ln += 1
            pending_brk = False
            kept = []
            for w in words:
                if bad & set(w) or (name != "v101" and not _AZ.match(w)):
                    pending_brk = True
                    continue
                kept.append((w, pending_brk))
                pending_brk = False
            for k, (w, b) in enumerate(kept):
                toks.append({"w": w, "u": units(w), "pg": pg, "ln": ln, "li": k == 0,
                             "lf": k == len(kept) - 1, "pi": False, "brk": b,
                             "cu": None, "hd": None, "se": None})
    return toks


def load_gibberish_samples():
    """The 38 human-written gibberish transcriptions of Gaskell & Bowern (2022).
    Returns {sample_name: tokens}; each sample is one page; letters are the units."""
    out = {}
    for p in sorted((_GB / "gibberish_transcriptions").glob("*.txt")):
        lines = []
        for l in p.read_text(encoding="utf-8", errors="replace").splitlines():
            ws = [re.sub(r"[^a-z]", "", w.lower()) for w in l.split()]
            ws = [w for w in ws if w]
            if ws:
                lines.append(ws)
        toks = make_tokens([lines], list)
        if len(toks) >= 100:
            out[p.stem.replace("Gibberish - ", "")] = toks
    return out


def standard_corpora(include_alt_translit=True):
    """name -> tokens.  The lib10 corpora plus the published external ones."""
    c = {"voynich_running": L.load_corpus("voynich_running")}
    c["voynich_running_spaces_merged"] = L.merge_uncertain_spaces(L.load_corpus("voynich_running"))
    if include_alt_translit:
        c["voynich_v101_GC"] = load_gb_voynich("v101")
        c["voynich_takahashi_eva"] = load_gb_voynich("eva_basic")
    for name in L.LANGUAGE_CORPORA:
        c[name] = L.load_corpus(name)  # pseudo segmentation: Voynich's line/page skeleton
    c["timm_schinner_generated"] = load_timm_schinner()
    c["naibbe_pliny_ciphertext"] = load_naibbe()
    return c


# --------------------------------------------------------------------------
# nulls
# --------------------------------------------------------------------------

def same_position_shuffle(tokens, seed, cap=12):
    """Permute words among tokens of the SAME PAGE that sit at the SAME POSITION in
    their line (0, 1, 2, ... counted from the line start, capped; the line-final token
    is its own class).  Keeps every page's word bag and the whole profile of word
    properties by line position; destroys which words follow which.  Used to separate
    'sequence dependence' from 'line-position structure'."""
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    classes = {}
    pos = 0
    for i, t in enumerate(tokens):
        pos = 0 if t["li"] else pos + 1
        key = (t["pg"], "F" if (t["lf"] and not t["li"]) else min(pos, cap))
        classes.setdefault(key, []).append(i)
    for idxs in classes.values():
        perm = idxs[:]
        rng.shuffle(perm)
        for i, j in zip(idxs, perm):
            out[i]["w"], out[i]["u"] = tokens[j]["w"], tokens[j]["u"]
    return out


def shuffle(tokens, kind, seed):
    if kind == "same_position":
        return same_position_shuffle(tokens, seed)
    return L.shuffle_tokens(tokens, kind, seed)


def _worker(args):
    stat_fn, tokens, kind, seed = args
    return stat_fn(shuffle(tokens, kind, seed))


def summarize(real, vals):
    vals = np.asarray(vals, dtype=np.float64)
    mean = float(vals.mean())
    sd = float(vals.std(ddof=1))
    return {"real": float(real), "null_mean": mean, "null_sd": sd,
            "z": (float(real) - mean) / sd if sd > 1e-12 else None,
            "diff": float(real) - mean,
            "null_min": float(vals.min()), "null_max": float(vals.max())}


def against_nulls(stat_fn, tokens, kinds, pool, n_seeds=N_SEEDS, seed0=SEED0):
    """stat_fn: tokens -> {name: float} (module-level function).
    Returns {kind: {name: {real, null_mean, null_sd, z, diff, ...}}}."""
    real = stat_fn(tokens)
    out = {}
    for kind in kinds:
        rows = pool.map(_worker, [(stat_fn, tokens, kind, seed0 + s) for s in range(n_seeds)])
        out[kind] = {k: dict(summarize(real[k], [r[k] for r in rows]), n_seeds=n_seeds) for k in real}
    return out


def make_pool():
    return multiprocessing.Pool(min(16, multiprocessing.cpu_count()))


def r4(x):
    return None if x is None else round(float(x), 4)
