#!/usr/bin/env python3
"""Round 53 line-grammar simulators (prereg scripts53/PREREG53_LINE_GRAMMAR.md).

Every line is generated as its own unit. Word sources (bases): grille (round-37 F4 per
section x Currier cell), gscL (grille + copying within the current line only), gsc3 (round-47
gsc, copying from the previous 3 lines), abbr (round-37 abbr_heavy stream, one random chunk per
line). Rules: J within-line junction, TW independent first-glyph twin variation, LS prefix+stem
line start (+ bare-stem conversion + first-unit map), ALT first-glyph alternation, LE line-end map.
FIT tables and calibrated parameters: results53/fit.json (531_fit.py).

make(name, seed) -> token list on the voynich_running 10b skeleton.
"""
import sys, json, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common53 as K53  # noqa: E402
import sim47 as H  # noqa: E402
import sim37 as S  # noqa: E402

N_CAND = 8
R_GRILLE = 40
P_COPY_LINE = 0.5
TWIN = {"qo": "o", "o": "qo", "ch": "sh", "sh": "ch"}

# name, base, rules (J, TW, LS, ALT, LE), parameter source base
SETTINGS = [
    ("LG_grille", "grille", "J TW LS ALT LE", "grille"),
    ("LG_gscL", "gscL", "J TW LS ALT LE", "gscL"),
    ("LG_gsc3", "gsc3", "J TW LS ALT LE", "gsc3"),
    ("LG_abbr", "abbr", "TW LS ALT LE", "abbr"),
    ("LG_gscL_noJ", "gscL", "TW LS ALT LE", "gscL"),
    ("LG_gscL_noLS", "gscL", "J TW ALT LE", "gscL"),
    ("LG_gscL_noALT", "gscL", "J TW LS LE", "gscL"),
    ("LG_gscL_noLE", "gscL", "J TW LS ALT", "gscL"),
    ("LG_gscL_noTW", "gscL", "J LS ALT LE", "gscL"),
]
INDEX = {s[0]: i for i, s in enumerate(SETTINGS)}
BASES = ["grille", "gscL", "gsc3", "abbr"]
COMPARE = ["grille_cell_EO", "gsc_LSV_LE_TM4"]
_FIT = {}


def load_fit():
    if "fit" not in _FIT:
        _FIT["fit"] = json.load(open(K53.RES / "fit.json"))
    return _FIT["fit"]


def gen_seed(name, seed):
    return 53000 + 100 * INDEX[name] + seed


def generate(seed, base, rules, tab, par):
    """tab: FIT tables; par: dict(lam, p_qo, p_ch, a)."""
    rng = random.Random(seed)
    voy = S.skeleton()
    rules = set(rules.split())
    lam = par["lam"] if "J" in rules and base != "abbr" else 0.0
    p_qo = par["p_qo"] if "TW" in rules else 0.0
    p_ch = par["p_ch"] if "TW" in rules else 0.0
    a_alt = par["a"] if "ALT" in rules else 0.0
    T, P = tab["T"], tab["P"]
    lst = tab["ls_table"]
    ls_w = [e for _, _, e in lst]
    pm_u = list(tab["prefix_marg"])
    pm_w = [tab["prefix_marg"][u] for u in pm_u]
    fu, le = tab["fu_map"], tab["le_map"]

    tables, ptr = {}, {}

    def grille_rows(t, k):
        key = (t.get("se"), t.get("cu"))
        if key not in tables:
            tables[key] = S._table(rng, R_GRILLE)
            ptr[key] = rng.randrange(R_GRILLE)
        rows, d1, d2 = tables[key]
        out = []
        for j in range(k):
            r = (ptr[key] + j) % R_GRILLE
            u = list(rows[r][0]) + list(rows[(r + d1) % R_GRILLE][1]) + list(rows[(r + d2) % R_GRILLE][2])
            out.append(u or list(rows[(r + d2) % R_GRILLE][2]) or ["y"])
        return key, out

    def advance(key):
        ptr[key] = (ptr[key] + 1) % R_GRILLE

    def copy_edit(pool):
        w = list(rng.choice(pool))
        for _ in range(1 if rng.random() < 0.7 else 2):
            w = S.edit(rng, w)
        return w

    def tw(w):
        if w and w[0] in TWIN:
            p = p_qo if w[0] in ("qo", "o") else p_ch
            if p and rng.random() < p:
                return [TWIN[w[0]]] + w[1:]
        return w

    stream = None
    if base == "abbr":
        stream = [list(t["u"]) for t in S.make("abbr_heavy", seed % 100000)]

    def remap_first(w, m):
        if w and w[0] in m["change"] and rng.random() < m["change"][w[0]]:
            new = rng.choices(m["ex_units"], weights=m["ex_w"])[0]
            return [new] + w[1:] if (len(w) >= 2 and rng.random() < 0.5) else [new] + w
        return w

    def remap_last(w, m):
        if w and w[-1] in m["change"] and rng.random() < m["change"][w[-1]]:
            new = rng.choices(m["ex_units"], weights=m["ex_w"])[0]
            return w[:-1] + [new] if len(w) >= 2 else w + [new]
        return w

    def linestart(w):
        if "".join(w) in K53.STEMS and rng.random() < tab["c"]:
            return [rng.choices(pm_u, weights=pm_w)[0]] + w
        if lst and rng.random() < tab["q"]:
            p, s, _ = rng.choices(lst, weights=ls_w)[0]
            return [p] + list(K53.STEM_UNITS[s])
        return remap_first(w, fu)

    out = [None] * len(voy)
    cur_pg, page_lines, prev_first = None, [], None
    for idx, _ in H._lines():
        t0 = voy[idx[0]]
        if t0["pg"] != cur_pg:
            cur_pg, page_lines, prev_first = t0["pg"], [], None
        n = len(idx)
        if base == "abbr":
            off = rng.randrange(len(stream))
            chunk = [list(stream[(off + j) % len(stream)]) for j in range(n)]
        written = []
        src = [w for ln in page_lines[-3:] for w in ln] if base == "gsc3" else None
        for j, i in enumerate(idx):
            t = voy[i]

            def draw(k):
                """k candidate words from the base source (before TW)."""
                if base == "abbr":
                    return None, [chunk[j]]
                if base == "grille":
                    return grille_rows(t, k)
                if base == "gscL":
                    key, g = grille_rows(t, k)
                    if j == 0 or not written:
                        return (key, g)
                    return key, [copy_edit(written) if rng.random() < P_COPY_LINE else x for x in g]
                if base == "gsc3":
                    key, g = grille_rows(t, k)
                    if not page_lines:
                        return key, g
                    pool = src or written
                    return key, [x if (rng.random() < 0.30 or not pool) else copy_edit(pool) for x in g]
                raise ValueError(base)

            if j == 0:
                def first_word():
                    key, c = draw(1)
                    if key is not None:
                        advance(key)
                    w = tw(c[0]) or ["y"]
                    if "LS" in rules and not t["pi"]:
                        w = linestart(w)
                    return w
                w = first_word()
                if a_alt and not t["pi"] and prev_first is not None and w[0] == prev_first and rng.random() < a_alt:
                    for _ in range(20):
                        w = first_word()
                        if w[0] != prev_first:
                            break
            else:
                k = N_CAND if lam > 0 else 1
                key, c = draw(k)
                c = [tw(x) or ["y"] for x in c]
                if key is not None:
                    advance(key)
                if lam > 0 and len(c) > 1:
                    lu = written[-1][-1]
                    row = T.get(lu)
                    if row is None:
                        wts = [1.0] * len(c)
                    else:
                        wts = [(row.get(x[0], 1e-4) / P.get(x[0], 1e-4)) ** lam for x in c]
                    w = rng.choices(c, weights=wts)[0]
                else:
                    w = c[0]
            out[i] = w
            written.append(w)
        if "LE" in rules:
            written[-1] = remap_last(written[-1], le)
            out[idx[-1]] = written[-1]
        prev_first = None if t0["pi"] else written[0][0]
        page_lines.append(written)
    return S.lay(out)


def params_for(pbase, fit=None):
    fit = fit or load_fit()
    return fit["calibrated"][pbase]


def make(name, seed, fit=None, par=None):
    if name == "grille_cell_EO":
        return H.make(name, seed)
    if name == "gsc_LSV_LE_TM4":
        import sim51
        return sim51.make(name, seed)
    fit = fit or load_fit()
    _, base, rules, pbase = SETTINGS[INDEX[name]]
    par = par or params_for(pbase, fit)
    return generate(gen_seed(name, seed), base, rules, fit["tables"], par)
