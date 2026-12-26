"""Round 46 shared code: EVA line parsing (ZL3b, RF1b), the unit alphabet, line crops, CER.

Unit alphabet (one code point per written unit, so kraken's CTC sees each EVA glyph group as
one symbol):
    single EVA letters a..z      -> themselves
    ch sh cth ckh cph cfh        -> C S T K P F
    qo                           -> q + o (two symbols)
    @NNN;  (odd glyph codes)     -> chr(0xE000 + NNN)
    {c@NNN;h} (odd-glyph bench)  -> chr(0xE400 + NNN)
    word break (. , <->)         -> ' '
Alternatives [a:b] keep the first reading (ZL convention).  '!', '%' and "'" are dropped.
A line that contains '?' (illegible) is flagged `has_q` and kept out of training and scoring.
"""
import json
import os
import pathlib
import re

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "4")
os.environ["CUDA_VISIBLE_DEVICES"] = ""          # CPU only, always

BASE = pathlib.Path(__file__).resolve().parent.parent
RESULTS = BASE / "results46"
VAR = BASE / "var" / "round46"
SRC = BASE / "ledger" / "sources" / "voynich_nu_transliterations"
ZL = SRC / "ZL3b-n.txt"
RF = SRC / "RF1b-e.txt"
R17 = BASE / "results17"
KRAKEN_VENV = BASE / "var" / "ocr-models" / "kraken" / "venv"
SEED = 20261121

LINE_RE = re.compile(r"<(f[0-9]+[rv][0-9]*|fRos)\.([0-9a-z]+),([^>]*)>\s*(.*)")
MULTI = {"cth": "T", "ckh": "K", "cph": "P", "cfh": "F", "ch": "C", "sh": "S"}
UNIT_OF = {v: k for k, v in MULTI.items()}


def dump(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=float, ensure_ascii=False))


def raw_lines(path):
    out = {}
    for line in open(path, encoding="latin-1"):
        m = LINE_RE.match(line.rstrip("\r\n"))
        if m:
            out[f"{m.group(1)}.{m.group(2)}"] = (m.group(3), m.group(4))
    return out


def encode(raw):
    """IVTFF line text -> (label string in the unit alphabet, boundary kinds, has_q).
    boundary kinds: one entry per ' ' in the label: 'dot' (.), 'comma' (,), 'draw' (<->)."""
    t = re.sub(r"<[-~]>", "\x01", raw)          # drawing break
    t = re.sub(r"<[^>]*>", "", t)              # comments and markers
    out, kinds, has_q = [], [], False

    def sep(kind):
        if out and out[-1] != " ":
            out.append(" ")
            kinds.append(kind)
        elif out and kinds and kind == "draw":
            kinds[-1] = "draw"

    def body(s):
        nonlocal has_q
        i = 0
        while i < len(s):
            c = s[i]
            if c in ".,\x01":
                sep({".": "dot", ",": "comma", "\x01": "draw"}[c]); i += 1; continue
            if c == "[":
                j = s.index("]", i)
                body(s[i + 1:j].split(":")[0]); i = j + 1; continue
            if c == "{":
                j = s.index("}", i)
                inner = s[i + 1:j]
                m = re.fullmatch(r"c@(\d+);h", inner)
                if m:
                    out.append(chr(0xE400 + int(m.group(1))))
                else:
                    body(inner)
                i = j + 1; continue
            if c == "@":
                j = s.index(";", i)
                out.append(chr(0xE000 + int(s[i + 1:j]))); i = j + 1; continue
            if c in "!%'":
                i += 1; continue
            if c == "?" or c == "*":
                has_q = True; out.append("?"); i += 1; continue
            for m_, sym in MULTI.items():
                if s.startswith(m_, i):
                    out.append(sym); i += len(m_); break
            else:
                if "a" <= c <= "z":
                    out.append(c)
                i += 1
    body(t)
    while out and out[-1] == " ":
        out.pop(); kinds.pop()
    return "".join(out), kinds, has_q


def readable(label):
    """unit-alphabet string -> EVA-like display string"""
    s = []
    for c in label:
        if c in UNIT_OF:
            s.append(UNIT_OF[c])
        elif 0xE400 <= ord(c) < 0xE800:
            s.append("{c@%d;h}" % (ord(c) - 0xE400))
        elif 0xE000 <= ord(c) < 0xE400:
            s.append("@%d;" % (ord(c) - 0xE000))
        else:
            s.append(c)
    return "".join(s)


def unit_name(c):
    return readable(c) if c != " " else "<sp>"


# RF1b's three frequent variant codes (results35/README.md): @152 = a d-variant, @222 = a y-variant.
# @221 stands for o, a or y and has no single EVA equivalent, so it is left as its own symbol.
RF_FOLD = {chr(0xE000 + 152): "d", chr(0xE000 + 222): "y"}


def fold_rf(label):
    return "".join(RF_FOLD.get(c, c) for c in label)


# ------------------------------------------------------------------ edit distance
def levenshtein_ops(a, b):
    """Optimal alignment of a (hypothesis) to b (reference).
    Returns (distance, ops) with ops = [(op, a_char or None, b_char or None, ai, bi)],
    op in {'=', 'S', 'I', 'D'}  (I = extra char in hypothesis, D = reference char missed)."""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        ai = a[i - 1]
        Di, Dp = D[i], D[i - 1]
        for j in range(1, m + 1):
            Di[j] = min(Dp[j] + 1, Di[j - 1] + 1, Dp[j - 1] + (ai != b[j - 1]))
    ops, i, j = [], n, m
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            ops.append(("=" if a[i - 1] == b[j - 1] else "S", a[i - 1], b[j - 1], i - 1, j - 1)); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            ops.append(("I", a[i - 1], None, i - 1, None)); i -= 1
        else:
            ops.append(("D", None, b[j - 1], None, j - 1)); j -= 1
    return D[n][m], ops[::-1]


def lev(a, b):
    n, m = len(a), len(b)
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        ai = a[i - 1]
        for j in range(1, m + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ai != b[j - 1]))
        prev = cur
    return prev[m]


def cer(pairs, nospace=False):
    """pairs: [(hyp, ref)] -> (errors, ref chars, CER)"""
    e = n = 0
    for h, r in pairs:
        if nospace:
            h, r = h.replace(" ", ""), r.replace(" ", "")
        e += lev(h, r)
        n += len(r)
    return e, n, (e / n if n else float("nan"))
