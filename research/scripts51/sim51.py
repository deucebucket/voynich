#!/usr/bin/env python3
"""Round 51 simulators (prereg scripts51/PREREG51_LINE_START_TWINS.md, Part B4).

Self-citation bases from rounds 37/47 (gsc = grille vocabulary + line-lookback copying;
sc_k3 = round-37 F3 line-lookback copying, p_fresh 0.10) with position-dependent edits:
  TM   first-glyph twin mutation of copied words (qo<->o, ch<->sh), p_t 0.2 / 0.4
  LSP  line-start prefix on anything (top-6 round-47 opener units), q 0.5
  LSX  line-start prefix on the commonest word of the previous 3 lines, q 0.4
  LSV  line-start word from a 24-word lexicon per Currier language, q 0.3
  LE   line-end marker (round-47 rule M) at fixed rate 0.17
make(name, seed) -> token list on the voynich_running 10b skeleton.
"""
import sys, pathlib, random, collections
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts47"))
sys.path.insert(0, str(BASE / "scripts37"))
import sim47 as H  # noqa: E402
import sim37 as S  # noqa: E402

L = S.L
LE_RATE = 0.17
TWINSWAP = {"qo": "o", "o": "qo", "ch": "sh", "sh": "ch"}

# name, base, p_t, line-start rule, LE
SETTINGS = [
    ("gsc_TM", "gsc", 0.2, None, False),
    ("gsc_LE_TM", "gsc", 0.2, None, True),
    ("gsc_LSP_LE_TM", "gsc", 0.2, "LSP", True),
    ("gsc_LSX_LE_TM", "gsc", 0.2, "LSX", True),
    ("gsc_LSV_LE_TM", "gsc", 0.2, "LSV", True),
    ("gsc_LSV_LE_TM4", "gsc", 0.4, "LSV", True),
    ("gsc_LSX_LE_TM4", "gsc", 0.4, "LSX", True),
    ("sc_k3_LSV_LE_TM", "sc_k3", 0.2, "LSV", True),
    ("sc_k3_LSX_LE_TM", "sc_k3", 0.2, "LSX", True),
]
INDEX = {s[0]: i for i, s in enumerate(SETTINGS)}
LSRULE = {s[0]: (s[3] or "none") for s in SETTINGS}
TMRULE = {s[0]: ("TM4" if s[2] >= 0.4 else "TM") for s in SETTINGS}


def gen_seed(name, seed):
    return 51000 + 100 * INDEX[name] + seed


def openers6():
    units, wts = H.opener_dist()
    return units[:6], wts[:6]


def generate(seed, base, p_t, ls, le):
    rng = random.Random(seed)
    voy = S.skeleton()
    k = 3
    p_fresh = 0.30 if base == "gsc" else 0.10
    R = 40
    tables, ptr = {}, {}

    def grille_word(t):
        key = (t.get("se"), t.get("cu"))
        if key not in tables:
            tables[key] = S._table(rng, R)
            ptr[key] = rng.randrange(R)
        rows, d1, d2 = tables[key]
        r = ptr[key]
        ptr[key] = (r + 1) % R
        u = list(rows[r][0]) + list(rows[(r + d1) % R][1]) + list(rows[(r + d2) % R][2])
        return u or list(rows[(r + d2) % R][2]) or ["y"]

    fresh = grille_word if base == "gsc" else (lambda t: S.fresh_word(rng))
    ou, ow = openers6()
    lex = {}
    if ls == "LSV":
        lrng = random.Random(seed * 13 + 5)
        for cu in ("A", "B", None):
            words = []
            seen = set()
            while len(words) < 24:
                w = S.fresh_word(lrng)
                if tuple(w) not in seen and w:
                    seen.add(tuple(w))
                    words.append(w)
            lex[cu] = words
        lw = [1.0 / (r + 1) for r in range(24)]

    out = [None] * len(voy)
    cur_pg, page_lines = None, []
    for idx, _ in H._lines():
        pg = voy[idx[0]]["pg"]
        if pg != cur_pg:
            cur_pg, page_lines = pg, []
        written = []
        for j, i in enumerate(idx):
            src = [w for ln in page_lines[-k:] for w in ln]
            if not page_lines or rng.random() < p_fresh:
                w = fresh(voy[i])
            else:
                pool = src or written
                if not pool:
                    w = fresh(voy[i])
                else:
                    w = list(rng.choice(pool))
                    for _ in range(1 if rng.random() < 0.7 else 2):
                        w = S.edit(rng, w)
                    if p_t and w and w[0] in TWINSWAP and rng.random() < p_t:
                        w = [TWINSWAP[w[0]]] + w[1:]
            w = w or fresh(voy[i])
            if j == 0 and not voy[i]["pi"] and ls:
                if ls == "LSP" and rng.random() < 0.5:
                    w = [rng.choices(ou, weights=ow)[0]] + w
                elif ls == "LSX" and rng.random() < 0.4:
                    if src:
                        c = collections.Counter(tuple(x) for x in src)
                        top = max(c.values())
                        x = list(rng.choice(sorted(t for t, n in c.items() if n == top)))
                    else:
                        x = fresh(voy[i])
                    w = [rng.choices(ou, weights=ow)[0]] + x
                elif ls == "LSV" and rng.random() < 0.3:
                    w = list(rng.choices(lex[voy[i].get("cu")], weights=lw)[0])
            out[i] = w
            written.append(w)
        page_lines.append(written)
    toks = S.lay(out)
    if le:
        toks = H.rule_M(toks, random.Random(seed * 7 + 1), LE_RATE)
    return toks


def make(name, seed, info=None):
    _, base, p_t, ls, le = SETTINGS[INDEX[name]]
    return generate(gen_seed(name, seed), base, p_t, ls, le)
