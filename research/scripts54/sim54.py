#!/usr/bin/env python3
"""Round 54 simulators (prereg scripts54/PREREG54_WORD_SOURCE.md).

Round 53's line grammar (J, TW, LS, ALT, LE; tables from results53/fit.json) with the word source
varied: grilleF (round-53 grille on FIT pools), rugg (larger 3-part table, 4 hole patterns), slot
(12-slot grammar fitted on FIT), timmL (self-citation within the line), abbrLat / abbrIt (round-37
F2 abbr_heavy on Pliny / Italian prose), verbLat (round-37 F1 verbose_bede). Added rules: LES
(section-specific line-end maps) and PO (paragraph opener). All Voynich word material from FIT.

make(name, seed) -> token list on the voynich_running 10b skeleton.
"""
import sys, json, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common54 as K54  # noqa: E402
K53 = K54.K53
import sim53 as M53  # noqa: E402
S = M53.S   # sim37 (shared module object, its pools are replaced by FIT pools below)
H = M53.H   # sim47
K54.install_fit_pools(S)

N_CAND = 8
R_GRILLE = 40
N_HOLES = 4
TWIN = M53.TWIN
TEXT = {"abbrLat", "abbrIt", "verbLat"}

# name, base, rules, parameter source base
SETTINGS = [
    ("W_grilleF", "grilleF", "J TW LS ALT LES PO", "grilleF"),
    ("W_rugg", "rugg", "J TW LS ALT LES PO", "rugg"),
    ("W_slot", "slot", "J TW LS ALT LES PO", "slot"),
    ("W_timmL", "timmL", "J TW LS ALT LES PO", "timmL"),
    ("W_abbrLat", "abbrLat", "J TW LS ALT LES PO", "abbrLat"),
    ("W_abbrIt", "abbrIt", "J TW LS ALT LES PO", "abbrIt"),
    ("W_verbLat", "verbLat", "J TW LS ALT LES PO", "verbLat"),
    ("W_grilleF_G53", "grilleF", "J TW LS ALT LE", "grilleF"),
    ("W_grilleF_noPO", "grilleF", "J TW LS ALT LES", "grilleF"),
]
INDEX = {s[0]: i for i, s in enumerate(SETTINGS)}
BASES = ["grilleF", "rugg", "slot", "timmL", "abbrLat", "abbrIt", "verbLat"]
G54 = [s[0] for s in SETTINGS[:7]]
COMPARE = ["LG_grille", "grille_cell_EO"]
_FIT = {}


def load_fit():
    if "fit" not in _FIT:
        _FIT["fit"] = json.load(open(K54.RES / "fit.json"))
        _FIT["t53"] = json.load(open(K54.FIT53))["tables"]
    return _FIT["fit"], _FIT["t53"]


def gen_seed(name, seed):
    return 54000 + 100 * INDEX[name] + seed


# ------------------------------------------------------------------ text streams (d, e)
def f2_words(seed, words, mode="heavy"):
    """round-37 F2 on any word list (same signs, same rules); returns unit lists."""
    rng = random.Random(seed)
    lf = __import__("collections").Counter(ch for w in words for ch in w)
    m = S.rank_match(rng, lf)
    P = S.pools()
    pre_ch = S.draw_chunks(rng, P["ini"], len(S.PREFIXES), (0.6, 0.4, 0))
    fin_ch = S.draw_chunks(rng, P["fin"], len(S.ENDINGS) + 2, (0.6, 0.4, 0))
    sign = dict(zip(S.PREFIXES, pre_ch))
    sign.update(dict(zip(S.ENDINGS + ["CONTR", "SUSP"], fin_ch)))
    c = __import__("collections").Counter(w for w in words if len(w) >= 4)
    top40 = {w for w, _ in c.most_common(40)} if mode == "heavy" else set()
    out = []
    for w in words:
        if w in top40:
            out.append([m[w[0]], m[w[-1]]] + list(sign["CONTR"]))
            continue
        head, tail, body = [], [], w
        for p in S.PREFIXES:
            if body.startswith(p) and len(body) > len(p) + 1:
                head = list(sign[p])
                body = body[len(p):]
                break
        for e in S.ENDINGS:
            if body.endswith(e) and len(body) > len(e):
                tail = list(sign[e])
                body = body[:-len(e)]
                break
        if mode == "heavy" and len(body) >= 6 and rng.random() < 0.5:
            body = body[:3]
            tail = list(sign["SUSP"])
        u = head + [m[ch] for ch in body] + tail
        out.append(u or [m[w[0]]])
    return out


def text_stream(base, seed):
    if base == "abbrLat":
        rng = random.Random(seed)
        words = S.source_words("pliny", rng, len(S.skeleton()))
        return f2_words(seed + 1, words)
    if base == "abbrIt":
        rng = random.Random(seed)
        words = S.source_words("italian_prose", rng, len(S.skeleton()))
        return f2_words(seed + 1, words)
    if base == "verbLat":
        return [list(t["u"]) for t in S.f1(seed, "latin_bede", "letters")]
    raise ValueError(base)


# ------------------------------------------------------------------ generator
def generate(seed, base, rules, fit, par):
    """fit: round-54 fit.json dict (+ round-53 tables); par: lam, p_qo, p_ch, a, p_po, src."""
    t53 = fit["t53"]
    rng = random.Random(seed)
    voy = S.skeleton()
    rules = set(rules.split())
    lam = par["lam"] if "J" in rules else 0.0
    p_qo = par["p_qo"] if "TW" in rules else 0.0
    p_ch = par["p_ch"] if "TW" in rules else 0.0
    a_alt = par["a"] if "ALT" in rules else 0.0
    p_po = par.get("p_po", 0.0) if "PO" in rules else 0.0
    T, P = t53["T"], t53["P"]
    lst = t53["ls_table"]
    ls_w = [e for _, _, e in lst]
    pm_u = list(t53["prefix_marg"])
    pm_w = [t53["prefix_marg"][u] for u in pm_u]
    fu, le = t53["fu_map"], t53["le_map"]
    les = fit["les"]
    po = fit["po"]
    slotgen = K54.SlotGen(fit["slot"]) if base == "slot" else None
    R = int(par.get("src", R_GRILLE)) if base == "rugg" else R_GRILLE
    p_fresh = float(par.get("src", 0.3)) if base == "timmL" else None

    tables, ptr = {}, {}

    def cell_table(t):
        key = (t.get("se"), t.get("cu"))
        if key not in tables:
            rows, d1, d2 = S._table(rng, R)
            holes = [(d1, d2)] + [(rng.randrange(1, R), rng.randrange(1, R)) for _ in range(N_HOLES - 1)]
            tables[key] = (rows, holes)
            ptr[key] = rng.randrange(R)
        return key

    def grille_rows(t, k, rugg=False):
        key = cell_table(t)
        rows, holes = tables[key]
        out = []
        for j in range(k):
            r = (ptr[key] + j) % R
            d1, d2 = rng.choice(holes) if rugg else holes[0]
            u = list(rows[r][0]) + list(rows[(r + d1) % R][1]) + list(rows[(r + d2) % R][2])
            out.append(u or list(rows[(r + d2) % R][2]) or ["y"])
        return key, out

    def advance(key):
        ptr[key] = (ptr[key] + 1) % R

    def copy_edit(pool):
        w = list(rng.choice(pool))
        for _ in range(1 if rng.random() < 0.7 else 2):
            w = S.edit(rng, w)
        return w or S.fresh_word(rng)

    def tw(w):
        if w and w[0] in TWIN:
            p = p_qo if w[0] in ("qo", "o") else p_ch
            if p and rng.random() < p:
                return [TWIN[w[0]]] + w[1:]
        return w

    stream = text_stream(base, seed) if base in TEXT else None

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

    def les_map(t):
        lev, key = les["level"].get(f"{t.get('se')}|{t.get('cu')}", ["global", None])
        return le if lev == "global" else les["maps"][lev][key]

    def linestart(w):
        if "".join(w) in K53.STEMS and rng.random() < t53["c"]:
            return [rng.choices(pm_u, weights=pm_w)[0]] + w
        if lst and rng.random() < t53["q"]:
            p, s, _ = rng.choices(lst, weights=ls_w)[0]
            return [p] + list(K53.STEM_UNITS[s])
        return remap_first(w, fu)

    seen = set()
    out = [None] * len(voy)
    cur_pg, prev_first = None, None
    for idx, _ in H._lines():
        t0 = voy[idx[0]]
        if t0["pg"] != cur_pg:
            cur_pg, prev_first = t0["pg"], None
        n = len(idx)
        if stream is not None:
            off = rng.randrange(len(stream))
            win = [list(stream[(off + j) % len(stream)]) for j in range(min(N_CAND, n))]
            nxt = [off + len(win)]

        written = []
        for j, i in enumerate(idx):
            t = voy[i]

            def draw(k):
                """(key, k candidate words) from the base source, before TW."""
                if stream is not None:
                    return None, [list(x) for x in win[:k]]
                if base == "grilleF":
                    return grille_rows(t, k)
                if base == "rugg":
                    return grille_rows(t, k, rugg=True)
                if base == "slot":
                    return None, [slotgen.word(rng) for _ in range(k)]
                if base == "timmL":
                    if not written:
                        return None, [S.fresh_word(rng) or ["y"] for _ in range(k)]
                    return None, [S.fresh_word(rng) or ["y"] if rng.random() < p_fresh else copy_edit(written)
                                  for _ in range(k)]
                raise ValueError(base)

            def consume(pos):
                if stream is not None:
                    win.pop(pos)
                    win.append(list(stream[nxt[0] % len(stream)]))
                    nxt[0] += 1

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
                if p_po and t["pi"] and rng.random() < p_po:
                    for _ in range(20):
                        g = rng.choices(po["units"], weights=po["w"])[0]
                        key2, c = draw(1)
                        if key2 is not None:
                            advance(key2)
                        body = tw(c[0]) or ["y"]
                        cand = [g] + (body[1:] if (len(body) >= 3 and rng.random() < 0.5) else body)
                        if "".join(cand) not in seen:
                            break
                    w = cand
                consume(0)
            else:
                k = N_CAND if lam > 0 else 1
                key, c = draw(k)
                c = [tw(x) or ["y"] for x in c]
                if key is not None:
                    advance(key)
                pos = 0
                if lam > 0 and len(c) > 1:
                    lu = written[-1][-1]
                    row = T.get(lu)
                    if row is None:
                        wts = [1.0] * len(c)
                    else:
                        wts = [(row.get(x[0], 1e-4) / P.get(x[0], 1e-4)) ** lam for x in c]
                    pos = rng.choices(range(len(c)), weights=wts)[0]
                w = c[pos]
                consume(pos)
            out[i] = w
            written.append(w)
            seen.add("".join(w))
        if "LE" in rules or "LES" in rules:
            m = les_map(voy[idx[-1]]) if "LES" in rules else le
            written[-1] = remap_last(written[-1], m)
            out[idx[-1]] = written[-1]
            seen.add("".join(written[-1]))
        prev_first = None if t0["pi"] else written[0][0]
    return S.lay(out)


def make(name, seed, par=None):
    if name == "grille_cell_EO":
        return H.make(name, seed)
    fit, t53 = load_fit()
    _, base, rules, pbase = SETTINGS[INDEX[name]]
    par = par or fit["calibrated"][pbase]
    return generate(gen_seed(name, seed), base, rules, dict(fit, t53=t53), par)
