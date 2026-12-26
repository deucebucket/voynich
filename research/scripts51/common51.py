#!/usr/bin/env python3
"""Round 51 shared code (prereg scripts51/PREREG51_LINE_START_TWINS.md).

Corpora: Voynich 10b, lib10 language controls on the Voynich skeleton, Timm fake, shuffled
Voynich, texts with real line breaks (Gaskell-Bowern prints/editions) and the simulated
scribes HYP (hyphenating), SIGN (line-start sign) and LEX (line-start vocabulary).
Line helpers: eligible lines, breaks.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import re, sys, json, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts37"))
sys.path.insert(0, str(BASE / "scripts47"))
import common37 as C  # noqa: E402

L = C.L
RES = BASE / "results51"
RES.mkdir(exist_ok=True)
VERSION = "10b"
GB = (BASE / "ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/"
      "gaskell_bowern_2022/data/meaningful/texts")
REAL_TEXTS = {
    "coloquios_pt": "Historical - Portuguese - Technical - Coloquios dos simples.txt",
    "herbarium_de": "Historical - German - Technical - German Herbarium.txt",
    "pliny_la": "Historical - Latin - Technical - Pliny's Natural History.txt",
    "pittura_it": "Historical - Italian - Technical - Della Pittura.txt",
}
SHUF_SEED = 5101
LEX_SEED = 5102
SIGN_UNITS = ["p", "t", "s", "d", "y"]
SIGN_W = [0.3, 0.2, 0.2, 0.15, 0.15]
_CACHE = {}


def voynich():
    if "voy" not in _CACHE:
        _CACHE["voy"] = L.load_corpus("voynich_running", version=VERSION)
    return _CACHE["voy"]


def _finish(tokens):
    """Fill li/lf/par for a token list ordered by line."""
    par, k = None, -1
    for i, t in enumerate(tokens):
        t["li"] = i == 0 or tokens[i - 1]["ln"] != t["ln"]
        t["lf"] = i == len(tokens) - 1 or tokens[i + 1]["ln"] != t["ln"]
        if t.get("pi") or (i > 0 and tokens[i - 1]["pg"] != t["pg"]) or i == 0:
            k += 1
        if "par" not in t or t["par"] is None:
            t["par"] = f"P{k}"
        t.setdefault("lt", "paragraph")
        t.setdefault("brk", False)
    return tokens


def with_par(tokens):
    """Copy of a lib10 token list with a paragraph id (from pi) where none exists."""
    out = [dict(t, u=list(t["u"])) for t in tokens]
    if all(t.get("par") for t in out):
        return out
    k = -1
    for i, t in enumerate(out):
        if t.get("pi") or i == 0 or out[i - 1]["pg"] != t["pg"]:
            k += 1
        t["par"] = f"P{k}"
        t.setdefault("lt", "paragraph")
    return out


WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def real_text(name, page_lines=40):
    """Text with its own line breaks: tokens with letters as units. Hyphenated line ends
    ('-' at the end of a line directly after a letter) are removed, leaving both fragments."""
    raw = open(GB / REAL_TEXTS[name], encoding="utf-8").read().split("\n")
    toks, ln, par_new, k, nlines = [], 0, True, -1, 0
    for line in raw:
        s = line.rstrip()
        if not s.strip():
            par_new = True
            continue
        words = [w.lower() for w in WORD_RE.findall(s)]
        if not words:
            continue
        pg = f"p{nlines // page_lines}"
        if nlines % page_lines == 0:
            par_new = True
        nlines += 1
        ln += 1
        for j, w in enumerate(words):
            pi = par_new and j == 0
            if pi:
                k += 1
            toks.append({"w": w, "u": list(w), "pg": pg, "ln": f"{name}:{ln}", "pi": pi, "par": f"P{k}",
                         "lt": "paragraph", "cu": None, "hd": None, "se": None, "brk": False})
        par_new = False
    return _finish(toks)


def hyphen_count(name):
    raw = open(GB / REAL_TEXTS[name], encoding="utf-8").read().split("\n")
    return sum(1 for l in raw if re.search(r"[^\W\d_]-\s*$", l))


def hyp_scribe(width=40, page_lines=40, p_split=0.5, seed=5103, n_tokens=35000):
    """HYP: Bede laid into lines of `width` characters; a word that does not fit is split
    (prob p_split, at least 3 letters must fit) with the rest starting the next line."""
    rng = random.Random(seed)
    words = [t["w"] for t in L.load_corpus("latin_bede", seg="natural", version=VERSION)][:n_tokens]
    lines, cur, room = [], [], width
    for w in words:
        need = len(w) + (1 if cur else 0)
        if need <= room:
            cur.append(w)
            room -= need
            continue
        fit = room - (1 if cur else 0)
        if fit >= 3 and len(w) - fit >= 2 and rng.random() < p_split:
            cur.append(w[:fit])
            lines.append(cur)
            cur, room = [w[fit:]], width - len(w[fit:])
        else:
            lines.append(cur)
            cur, room = [w], width - len(w)
    if cur:
        lines.append(cur)
    toks, k = [], -1
    for li, ws in enumerate(lines):
        pg = f"p{li // page_lines}"
        for j, w in enumerate(ws):
            pi = (li % 10 == 0) and j == 0     # paragraph = 10 lines
            if pi:
                k += 1
            toks.append({"w": w, "u": list(w), "pg": pg, "ln": f"hyp:{li}", "pi": pi, "par": f"P{k}",
                         "lt": "paragraph", "cu": None, "hd": None, "se": None, "brk": False})
    return _finish(toks)


def shuffled(seed=SHUF_SEED):
    return with_par(L.shuffle_tokens(voynich(), "within_page", seed))


def eligible_lines(tokens):
    """Prereg A: paragraph text, >= 3 words, first token not pi, no @ unit in the first word.
    Returns list of index lists."""
    out = []
    for idx in L.groups(tokens, "ln"):
        t0 = tokens[idx[0]]
        if (t0.get("lt", "paragraph") == "paragraph" and len(idx) >= 3 and not t0.get("pi")
                and not any(x.startswith("@") for x in t0["u"])):
            out.append(idx)
    return out


def sign_scribe():
    toks = shuffled()
    rng = random.Random(SHUF_SEED + 11)
    for idx in eligible_lines(toks):
        if rng.random() < 0.5:
            t = toks[idx[0]]
            t["u"] = [rng.choices(SIGN_UNITS, weights=SIGN_W)[0]] + t["u"]
            t["w"] = "".join(t["u"])
    return toks


def lex_scribe():
    import sim37 as S
    toks = shuffled()
    lrng = random.Random(LEX_SEED)
    lex, seen = [], set()
    while len(lex) < 24:
        w = S.fresh_word(lrng)
        if w and tuple(w) not in seen:
            seen.add(tuple(w))
            lex.append(w)
    wts = [1.0 / (r + 1) for r in range(24)]
    rng = random.Random(SHUF_SEED + 12)
    for idx in eligible_lines(toks):
        if rng.random() < 0.3:
            t = toks[idx[0]]
            t["u"] = list(rng.choices(lex, weights=wts)[0])
            t["w"] = "".join(t["u"])
    return toks


def timm():
    return with_par(C.C36.timm_tokens(voynich(), 36))


def control(name):
    if name == "voynich":
        return with_par(voynich())
    if name == "shuffled":
        return shuffled()
    if name == "timm":
        return timm()
    if name == "encrypted_bede":
        return with_par(L.substitution_encrypt(L.load_corpus("latin_bede", version=VERSION), seed=1)[0])
    if name in ("latin_bede", "italian_dante"):
        return with_par(L.load_corpus(name, version=VERSION))
    if name in REAL_TEXTS:
        return real_text(name)
    if name == "HYP":
        return hyp_scribe()
    if name == "SIGN":
        return sign_scribe()
    if name == "LEX":
        return lex_scribe()
    raise ValueError(name)


CORPORA = ["voynich", "shuffled", "timm", "latin_bede", "italian_dante", "encrypted_bede",
           "coloquios_pt", "herbarium_de", "pliny_la", "pittura_it", "HYP", "SIGN", "LEX"]


def breaks(tokens):
    """Prereg A3 breaks: consecutive lines in the same paragraph, both paragraph text, second line
    eligible, previous line's last word without @ units. Returns list of (i_last_prev, i_first_next)."""
    lines = L.groups(tokens, "ln")
    elig = {idx[0] for idx in eligible_lines(tokens)}
    out = []
    for a, b in zip(lines[:-1], lines[1:]):
        ta, tb = tokens[a[-1]], tokens[b[0]]
        if b[0] not in elig or ta.get("par") != tb.get("par") or ta["pg"] != tb["pg"]:
            continue
        if ta.get("lt", "paragraph") != "paragraph" or any(x.startswith("@") for x in ta["u"]):
            continue
        out.append((a[-1], b[0]))
    return out


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    json.dump(clean(obj), open(path, "w"), indent=1, ensure_ascii=False)
