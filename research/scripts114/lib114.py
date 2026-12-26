"""Round 114 shared code: transliteration files, alphabet definitions, ZL alignment, small stats helpers.

Alphabet definitions are cited to voynich.nu's transliteration page (archived at
ledger/sources/voynich_nu_transliterations/index.html, Table 1: Bennett / FSG / Currier columns; Table 3:
basic EVA) and, for v101, to the empirical ZL alignment (the v101 tables are images: v101a.jpg, v101b.jpg).
"""
import collections
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
SRC = BASE / "ledger" / "sources" / "voynich_nu_transliterations"
OUT = BASE / "results114"
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

LINE_RE = re.compile(r"<(f[0-9]+[rv][0-9]*)\.([0-9a-z]+),([^>]*)>\s*(.*)")
RARE = re.compile(r"(@\d+;)")

FILES = {  # id -> (file, kind)
    "eva": ("ZL3b-n.txt", "eva"),
    "takahashi": ("IT2a-n.txt", "eva"),
    "rf1b": ("RF1b-e.txt", "eva"),
    "currier": ("CD2a-n.txt", "char"),
    "fsg": ("FG2a-n.txt", "char"),
    "v101": ("GC2a-n.txt", "char"),
}

# ---------------------------------------------------------------- Table 1 (voynich.nu), EVA -> code
# Rows read from the archived page: "D 4 4" = EVA q (Bennett D, FSG 4, Currier 4), etc. The EVA column of the
# table is an image; the EVA letter of each row is fixed by the aligned files (check in 1141, 'table1_check').
TABLE1 = {
    #  EVA      Bennett  FSG     Currier
    "q":     ("D", "4", "4"),
    "o":     ("O", "O", "O"),
    "d":     ("S", "8", "8"),
    "y":     ("G", "G", "9"),
    "s":     ("Z", "2", "2"),
    "l":     ("L", "E", "E"),
    "r":     ("Q", "R", "R"),
    "ch":    ("CT", "T", "S"),
    "sh":    ("ET", "S", "Z"),
    "t":     ("H", "H", "P"),
    "p":     ("P", "P", "B"),
    "k":     ("K", "D", "F"),
    "f":     ("F", "F", "V"),
    "cth":   ("CHT", "HZ", "Q"),
    "cph":   ("CPT", "PZ", "W"),
    "ckh":   ("CKT", "DZ", "X"),
    "cfh":   ("CFT", "FZ", "Y"),
    "a":     ("A", "A", "A"),
    "e":     ("C", "C", "C"),
    "i":     ("I", "I", "I"),
    "il":    ("IL", "IE", "G"),
    "iil":   ("IIL", "IIE", "H"),
    "iiil":  ("IIIL", "IIIE", "1"),
    "ir":    ("IQ", "IR", "T"),
    "iir":   ("IIQ", "IIR", "U"),
    "iiir":  ("IIIQ", "IIIR", "0"),
    "n":     ("U", "L", "D"),
    "in":    ("N", "N", "N"),
    "iin":   ("M", "M", "M"),
    "iiin":  ("IM", "IIIL", "3"),
    "m":     (None, "K", "J"),
    "im":    (None, "IK", "K"),
    "iim":   (None, "IIK", "L"),
    "iiim":  (None, "IIIK", "5"),
}
COL = {"bennett": 0, "fsg": 1, "currier": 2}


def table1_convert(eva_word, alphabet):
    """ZL word (EVA letters, @codes) -> the word in Bennett / FSG / Currier by Table 1, greedy longest match.
    Letters with no entry in that column become '?'. Returns (text, list of (eva_unit, code))."""
    col = COL[alphabet]
    keys = sorted((k for k, v in TABLE1.items() if v[col] is not None), key=len, reverse=True)
    out, pairs, i, w = [], [], 0, eva_word
    while i < len(w):
        if w[i] == "@":
            j = w.find(";", i)
            j = len(w) - 1 if j < 0 else j
            out.append("?"); pairs.append((w[i:j + 1], "?")); i = j + 1
            continue
        for k in keys:
            if w.startswith(k, i):
                c = TABLE1[k][col]
                out.append(c); pairs.append((k, c)); i += len(k)
                break
        else:
            out.append("?"); pairs.append((w[i], "?")); i += 1
    return "".join(out), pairs


# ---------------------------------------------------------------- Stolfi elements (our reading of his grammar)
# Stolfi's grammar (word-grammar.html) takes EVA letters as terminals and builds words from crust (q o a y d l
# r s, final m g), mantle (benches ch sh and e-runs) and core (gallows, benched gallows); his i-runs end in n r
# l m ('in', 'iin', 'ir' ...). We carve those groups as single elements. This is OUR approximation of his
# inventory, labelled as such everywhere.
STOLFI_UNITS = ["cth", "ckh", "cph", "cfh", "ch", "sh", "eee", "ee",
                "iiin", "iin", "in", "iiir", "iir", "ir", "iiil", "iil", "il", "iiim", "iim", "im"]


def stolfi_carve(w):
    return carve_letters(w, STOLFI_UNITS)


def carve_letters(w, multi):
    multi = sorted(multi, key=len, reverse=True)
    out = []
    for part in RARE.split(w):
        if not part:
            continue
        if part.startswith("@"):
            out.append(part)
            continue
        i = 0
        while i < len(part):
            for m in multi:
                if part.startswith(m, i):
                    out.append(m); i += len(m)
                    break
            else:
                out.append(part[i]); i += 1
    return out


# ---------------------------------------------------------------- IVTFF reading
def read_ivtff(alpha):
    """[{pg, loc, type, raw}] in file order."""
    fname, _ = FILES[alpha]
    rows = []
    for line in open(SRC / fname, encoding="latin-1"):
        m = LINE_RE.match(line.rstrip("\r\n"))
        if m:
            rows.append({"pg": m.group(1), "loc": f"{m.group(1)}.{m.group(2)}", "type": m.group(3),
                         "raw": m.group(4)})
    return rows


def clean(raw):
    """IVTFF line -> plain text with '.' and ',' separators; drawing breaks become '.'; comments and markers
    removed; [a:b] -> a; ligature braces removed; @NNN; kept."""
    t = re.sub(r"<[-~]>", ".", raw)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    return t


def words(text, uncertain=True):
    return [w for w in re.split(r"[.,]" if uncertain else r"[.]", text) if w]


def codes(word, kind):
    """split a word into the alphabet's codes: letters (EVA, char alphabets), @NNN; as one code"""
    out = []
    for part in RARE.split(word):
        if not part:
            continue
        if part.startswith("@"):
            out.append(part)
        else:
            out.extend(list(part.lower() if kind == "eva" else part))
    return out


def lines(alpha):
    """{loc: (type, clean text)}"""
    return {r["loc"]: (r["type"], clean(r["raw"])) for r in read_ivtff(alpha)}


# ---------------------------------------------------------------- EM segmental alignment
MAXLEN = 4


def align_em(pairs, iters=10):
    """pairs: Counter {(tuple(src codes), tuple(eva letters)): count}. Monotone alignment: each source code emits
    0..MAXLEN EVA letters. Returns (P, viterbi) where P[code][eva string] is the emission probability."""
    P = collections.defaultdict(lambda: collections.defaultdict(float))
    # start: uniform over lengths 1-3 (0 and 4 small)
    lenp = {0: 0.05, 1: 0.4, 2: 0.3, 3: 0.2, 4: 0.05}
    first = True
    for it in range(iters):
        C = collections.defaultdict(lambda: collections.defaultdict(float))
        for (s, t), cnt in pairs.items():
            m, n = len(s), len(t)
            if n > 16 or m > 14:
                continue

            def e(code, sub):
                if first:
                    return lenp.get(len(sub), 0.0)
                return P[code].get(sub, 1e-6)
            # forward
            F = [[0.0] * (n + 1) for _ in range(m + 1)]
            F[0][0] = 1.0
            for a in range(1, m + 1):
                for b in range(n + 1):
                    v = 0.0
                    for k in range(0, min(MAXLEN, b) + 1):
                        if F[a - 1][b - k]:
                            v += F[a - 1][b - k] * e(s[a - 1], "".join(t[b - k:b]))
                    F[a][b] = v
            Z = F[m][n]
            if Z <= 0:
                continue
            B = [[0.0] * (n + 1) for _ in range(m + 1)]
            B[m][n] = 1.0
            for a in range(m - 1, -1, -1):
                for b in range(n + 1):
                    v = 0.0
                    for k in range(0, min(MAXLEN, n - b) + 1):
                        if B[a + 1][b + k]:
                            v += e(s[a], "".join(t[b:b + k])) * B[a + 1][b + k]
                    B[a][b] = v
            for a in range(m):
                for b in range(n + 1):
                    if not F[a][b]:
                        continue
                    for k in range(0, min(MAXLEN, n - b) + 1):
                        if B[a + 1][b + k]:
                            sub = "".join(t[b:b + k])
                            p = F[a][b] * e(s[a], sub) * B[a + 1][b + k] / Z
                            if p > 1e-9:
                                C[s[a]][sub] += cnt * p
        first = False
        P = collections.defaultdict(lambda: collections.defaultdict(float))
        for code, d in C.items():
            tot = sum(d.values())
            for sub, v in d.items():
                if v / tot > 1e-5:
                    P[code][sub] = v / tot
    return P


def viterbi(s, t, P):
    m, n = len(s), len(t)
    NEG = -1e18
    V = [[NEG] * (n + 1) for _ in range(m + 1)]
    bp = [[0] * (n + 1) for _ in range(m + 1)]
    V[0][0] = 0.0
    for a in range(1, m + 1):
        for b in range(n + 1):
            for k in range(0, min(MAXLEN, b) + 1):
                if V[a - 1][b - k] == NEG:
                    continue
                p = P.get(s[a - 1], {}).get("".join(t[b - k:b]), 0.0)
                if p <= 0:
                    continue
                v = V[a - 1][b - k] + math.log(p)
                if v > V[a][b]:
                    V[a][b] = v; bp[a][b] = k
    if V[m][n] == NEG:
        return None
    out, b = [], n
    for a in range(m, 0, -1):
        k = bp[a][b]
        out.append((s[a - 1], "".join(t[b - k:b])))
        b -= k
    return out[::-1]


def aligned_word_pairs(alpha, uncertain=True):
    """word pairs (other alphabet word, ZL word) from loci present in both with the same word count."""
    zl = lines("eva")
    other = lines(alpha)
    kind = FILES[alpha][1]
    pairs = collections.Counter()
    n_lines = n_ok = n_words_both = 0
    for loc, (lt, t) in zl.items():
        if loc not in other:
            continue
        n_lines += 1
        zw, ow = words(t, uncertain), words(other[loc][1], uncertain)
        n_words_both += len(zw)
        if len(zw) != len(ow) or not zw:
            continue
        n_ok += 1
        for a, b in zip(ow, zw):
            if "?" in b or "*" in b or "!" in b:
                continue
            pairs[(tuple(codes(a, kind)), tuple(codes(b, "eva")))] += 1
    return pairs, dict(lines_both=n_lines, lines_same_word_count=n_ok, zl_words_on_shared_lines=n_words_both,
                       aligned_word_tokens=sum(pairs.values()))


# ---------------------------------------------------------------- helpers
def dump(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=float) + "\n")


def h2_units(words_units):
    """conditional entropy of the next unit given the previous, inside words (word boundaries included as a
    symbol, as lib10.H2 does for its own tokens)."""
    toks = [{"u": u} for u in words_units if u]
    return L.H2(toks) if hasattr(L, "H2") else None


def zsum(real, vals):
    import numpy as np
    v = np.asarray(vals, float)
    mu, sd = float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else 0.0
    return {"real": real, "null_mean": mu, "null_sd": sd, "z": (real - mu) / sd if sd > 0 else None,
            "ratio": real / mu if mu else None, "n_seeds": len(v)}
