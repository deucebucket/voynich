#!/usr/bin/env python3
"""Round 58 simulators (prereg scripts58/PREREG58_VERBOSE_SPACING.md).

Round 54's G54 line grammar (J TW LS ALT LES PO; round-53 tables + round-54 FIT tables) fed by a
verbose-cipher stream that is re-spaced: plaintext -> letter classes (G) -> positional groups from
the FIT chunk pools (table F1 / s / u) -> spacing rule (orig, group, k2, k3, syl, learn) -> n words.
SEQ reads the stream consecutively. VOY_* use the FIT pages' own words (controls for the spacing model).

make(name, seed) -> token list on the voynich_running 10b skeleton.
"""
import sys, json, random, pathlib, collections
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common58 as K58  # noqa: E402
K54 = K58.K54
K53 = K58.K53
sys.path.insert(0, str(K58.BASE / "scripts54"))
import sim54 as M54  # noqa: E402  (installs the FIT pools into sim37)
S = M54.S
H = M54.H
N_CAND = M54.N_CAND
R_GRILLE = M54.R_GRILLE
N_HOLES = M54.N_HOLES
TWIN = M54.TWIN
RULES = "J TW LS ALT LES PO"


def sp(lang, G=None, table="F1", spacing="orig", seq=False):
    return {"lang": lang, "G": G, "table": table, "spacing": spacing, "seq": seq}


B, I, A = "latin_bede", "italian_prose", "pliny_ab"
SETTINGS = [
    ("V_orig", sp(B)), ("V_group", sp(B, spacing="group")), ("V_k2", sp(B, spacing="k2")),
    ("V_k3", sp(B, spacing="k3")), ("V_syl", sp(B, spacing="syl")), ("V_learn", sp(B, spacing="learn")),
    ("V_T23s", sp(B, table="s")), ("V_T23u", sp(B, table="u")), ("V_T12u", sp(B, 12, "u")),
    ("V_T8u", sp(B, 8, "u")), ("V_T4u", sp(B, 4, "u")), ("V_T8u_learn", sp(B, 8, "u", "learn")),
    ("I_orig", sp(I)), ("I_syl", sp(I, spacing="syl")), ("I_learn", sp(I, spacing="learn")), ("I_T23u", sp(I, table="u")),
    ("A_orig", sp(A)), ("A_syl", sp(A, spacing="syl")), ("A_learn", sp(A, spacing="learn")), ("A_T23u", sp(A, table="u")),
    ("V_orig_seq", sp(B, seq=True)), ("V_learn_seq", sp(B, spacing="learn", seq=True)),
    ("SEL_seq", None),  # filled from results58/fit.json after FIT selection
    ("VOY_orig", {"lang": "voy_fit", "spacing": "orig", "seq": False}),
    ("VOY_learn", {"lang": "voy_fit", "spacing": "learn", "seq": False}),
]
INDEX = {s[0]: i for i, s in enumerate(SETTINGS)}
NAMES = [s[0] for s in SETTINGS]
CANDIDATES = NAMES[:20]
COMPARE = ["W_verbLat", "W_grilleF_noPO"]
_FIT = {}
_STREAM = {}


def gen_seed(name, seed):
    return 58000 + 100 * INDEX[name] + seed


def load_fit():
    if "fit" not in _FIT:
        f58 = json.load(open(K58.RES / "fit.json"))
        f54 = json.load(open(K54.RES / "fit.json"))
        t53 = json.load(open(K54.FIT53))["tables"]
        _FIT["fit"] = {"les": f54["les"], "po": f54["po"], "t53": t53, "space": f58["space_model"],
                       "calibrated": f58.get("calibrated", {}), "sel": f58.get("selected")}
    return _FIT["fit"]


def spec_of(name, fit=None):
    s = SETTINGS[INDEX[name]][1]
    if s is None:
        fit = fit or load_fit()
        if not fit.get("sel"):
            raise RuntimeError("SEL_seq needs the FIT selection in results58/fit.json")
        s = dict(SETTINGS[INDEX[fit["sel"]]][1], seq=True)
    return s


# ------------------------------------------------------------------ streams
_WORDS = {}


def plain_words(lang):
    if lang not in _WORDS:
        S.source_words(lang, random.Random(0), 1)  # fills sim37's cache
        _WORDS[lang] = S._CACHE[lang] if lang in ("pliny", "pliny_ab") else S._CACHE["full_" + lang]
    return _WORDS[lang]


def codebook(rng, lf, G, table):
    """Round-37 f1 codebook (same rng order): letter -> class, (pos, class) -> chunk."""
    if G is None:
        cls = {ch: ch for ch in lf}
        alphabet = sorted(lf)
    else:
        km = S.t9_keys(rng, lf, G)
        cls = dict(km)
        alphabet = list(range(G))
    P = S.pools()
    book = {}
    for pos, pool in (("i", P["ini"]), ("m", P["med"]), ("f", P["fin"])):
        ch = S.draw_chunks(rng, pool, len(alphabet), K58.LENP[table])
        for a, c in zip(alphabet, ch):
            book[(pos, a)] = c
    return cls, book


def encipher(w, cls, book):
    """list of groups (unit tuples) for plaintext word w (round-37 positional rule)."""
    w = "".join(ch for ch in w if ch in cls)  # R58 deviation D1: letters absent from the codebook sample are dropped
    n = len(w)
    return [book[("f" if i == n - 1 else ("i" if i == 0 else "m"), cls[ch])] for i, ch in enumerate(w)]


def build_stream(spec, seed, space=None):
    n = len(S.skeleton())
    lang = spec["lang"]
    if lang == "voy_fit":
        ws = [list(t["u"]) for t in K54.fit_tokens() if not K54.rare(t["u"])]
        if spec["spacing"] == "orig":
            return ws, {"distinct_groups": None}
        units = [u for w in ws for u in w]
        return K58.SpaceModel(space).segment(units, random.Random(seed + 7)), {"distinct_groups": None}
    rng = random.Random(seed)
    words = plain_words(lang)
    off = rng.randrange(len(words))       # = sim37.source_words(lang, rng, n)
    sample = [words[(off + i) % len(words)] for i in range(n)]
    lf = collections.Counter(ch for w in sample for ch in w)
    cls, book = codebook(rng, lf, spec.get("G"), spec.get("table", "F1"))
    distinct = {pos: len({c for (p, _), c in book.items() if p == pos}) for pos in "imf"}
    spacing = spec["spacing"]
    italian = lang.startswith("italian")
    out, j = [], 0
    rng2 = random.Random(seed + 7)
    model = K58.SpaceModel(space) if spacing == "learn" else None
    carry = []
    while len(out) < n:
        block = [words[(off + j + i) % len(words)] for i in range(4000)]
        j += 4000
        groups = [encipher(w, cls, book) for w in block]
        if spacing == "orig":
            out += [[u for g in gs for u in g] for gs in groups if gs]
        elif spacing == "group":
            out += [list(g) for gs in groups for g in gs]
        elif spacing in ("k2", "k3"):
            k = int(spacing[1])
            flat = carry + [g for gs in groups for g in gs]
            m = len(flat) // k * k
            out += [[u for g in flat[i:i + k] for u in g] for i in range(0, m, k)]
            carry = flat[m:]
        elif spacing == "syl":
            for w, gs in zip(block, groups):
                w = "".join(ch for ch in w if ch in cls)
                i = 0
                for L_ in (K58.syllabify(w, italian) if w else []):
                    out.append([u for g in gs[i:i + L_] for u in g])
                    i += L_
        elif spacing == "learn":
            units = [u for gs in groups for g in gs for u in g]
            out += model.segment(units, rng2)
        else:
            raise ValueError(spacing)
    return out[:n], {"distinct_groups": distinct}


def stream_for(spec, seed, fit):
    key = (json.dumps(spec, sort_keys=True), seed)
    if key not in _STREAM:
        if len(_STREAM) > 8:
            _STREAM.clear()
        _STREAM[key] = build_stream(spec, seed, fit.get("space"))[0]
    return _STREAM[key]


# ------------------------------------------------------------------ generator (round 54, text streams)
def generate(seed, spec, rules, fit, par):
    """Round 54 generate() for text streams (copied; changes marked R58): spec = stream spec dict,
    fit = round-54 fit.json dict + round-53 tables + round-58 space model; par: lam, p_qo, p_ch, a, p_po."""
    base = "text"  # R58: every round-58 source is a text stream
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
    R = R_GRILLE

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

    stream = stream_for(spec, seed, fit)  # R58
    seq = bool(spec.get("seq"))  # R58: SEQ reads the stream consecutively
    seq_pos = [rng.randrange(len(stream))] if seq else None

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
            off = seq_pos[0] if seq else rng.randrange(len(stream))  # R58
            win = [list(stream[(off + j) % len(stream)]) for j in range(min(N_CAND, n))]
            nxt = [off + len(win)]

        written = []
        for j, i in enumerate(idx):
            t = voy[i]

            def draw(k):
                """(key, k candidate words) from the base source, before TW."""
                if stream is not None:
                    return None, [list(x) for x in win[:k]]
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
        if seq:  # R58: next line starts at the first word not consumed by this line
            seq_pos[0] = (nxt[0] - len(win)) % len(stream)
        if "LE" in rules or "LES" in rules:
            m = les_map(voy[idx[-1]]) if "LES" in rules else le
            written[-1] = remap_last(written[-1], m)
            out[idx[-1]] = written[-1]
            seen.add("".join(written[-1]))
        prev_first = None if t0["pi"] else written[0][0]
    return S.lay(out)




def make(name, seed, par=None):
    fit = load_fit()
    spec = spec_of(name, fit)
    par = par or fit["calibrated"][name]
    return generate(gen_seed(name, seed), spec, RULES, fit, par)
