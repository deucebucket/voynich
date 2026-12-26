"""Shared helpers for round 40 (ZL parsing with line numbers, LCS in numpy)."""
import importlib.util
import pathlib
import re

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
ZL = BASE / "ledger/sources/voynich_nu_transliterations/ZL3b-n.txt"

_spec = importlib.util.spec_from_file_location("l180", BASE / "scripts18/180_label_tests.py")
l180 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(l180)
LINE_RE = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([^>]*)>\s*(.*)$")


def zl_lines(panel):
    """All ZL lines of a panel: dicts {n, loc, kind, sub, para_start, words(list of str), raw}."""
    out = []
    for raw in open(ZL, encoding="utf-8", errors="replace"):
        m = LINE_RE.match(raw.rstrip("\n"))
        if not m or m.group(1) != panel:
            continue
        loc = m.group(3)
        kind = loc[1] if len(loc) > 1 else "?"
        text = m.group(4)
        ps = "<%>" in text
        ct = l180.clean_text(text, False, kind)
        words = [w for w in re.split(r"[.,\s]+", ct) if w]
        out.append({"n": int(m.group(2)), "loc": loc, "kind": kind, "sub": loc[2:], "para_start": ps,
                    "words": words, "raw": text})
    return out


def units(w):
    return l180.units_of(w)


def lcs_len(a, b):
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(m):
        cur = [0] * (n + 1)
        for j in range(n):
            cur[j + 1] = prev[j] + 1 if a[i] == b[j] else max(prev[j + 1], cur[j])
        prev = cur
    return prev[n]


def lcs_many(A, B):
    """A (N,m), B (N,n) int arrays -> LCS length per row."""
    N, m = A.shape
    n = B.shape[1]
    prev = np.zeros((n + 1, N), dtype=np.int16)
    for i in range(m):
        cur = np.zeros((n + 1, N), dtype=np.int16)
        ai = A[:, i]
        for j in range(n):
            eq = ai == B[:, j]
            cur[j + 1] = np.where(eq, prev[j] + 1, np.maximum(prev[j + 1], cur[j]))
        prev = cur
    return prev[n].astype(np.int32)


def first_occ(X, sym):
    """X (N,L) ints; first index of sym in each row (assumes present)."""
    return np.argmax(X == sym, axis=1)


def tau_many(PA, PB):
    """PA, PB (N,s) first-occurrence positions of the shared symbols; Kendall tau-a (ties count 0)."""
    s = PA.shape[1]
    num = np.zeros(PA.shape[0])
    for i in range(s):
        for j in range(i + 1, s):
            num += np.sign(PA[:, i] - PA[:, j]) * np.sign(PB[:, i] - PB[:, j])
    return num / (s * (s - 1) / 2)
