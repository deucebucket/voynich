"""Round 35 shared code: the ZL odd-glyph (@NNN;) occurrences, the parallel RF1b / GC (v101) lines,
page images, and crop normalisation.

Descriptive audit only ("same shape, different name"): no statistics, no meanings.
"""
import json
import pathlib
import re

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
R35 = BASE / "results35"
SRC = BASE / "ledger" / "sources" / "voynich_nu_transliterations"
IMG = BASE / "library" / "manuscripts" / "voynich" / "source"
ZL = SRC / "ZL3b-n.txt"
RF = SRC / "RF1b-e.txt"
GC = SRC / "GC2a-n.txt"
import os
LOC = pathlib.Path(os.environ["LOC_FILE"]) if os.environ.get("LOC_FILE") else R35 / "locations.json"
SEED = 20261121

LINE_RE = re.compile(r"<(f[0-9]+[rv][0-9]*|fRos)\.([0-9a-z]+),([^>]*)>\s*(.*)")


def dump(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=float))


def raw_lines(path):
    """{locus: (type, raw text)} in file order (raw = IVTFF text, nothing resolved)."""
    out = {}
    for line in open(path, encoding="latin-1"):
        m = LINE_RE.match(line.rstrip("\r\n"))
        if m:
            out[f"{m.group(1)}.{m.group(2)}"] = (m.group(3), m.group(4))
    return out


def strip_comments(t):
    """drop inline comments <!...> and markers <%> <$> <-> etc. (drawing breaks become '.')"""
    t = re.sub(r"<[-~]>", ".", t)
    return re.sub(r"<[^>]*>", "", t)


def units_with_codes(t):
    """Tokenise a ZL text (comments already stripped) into a flat list of display units.
    Alternatives [a:b] keep the first reading but record the others.  Returns
    [(unit, word_index, alt_readings)], where unit is an EVA glyph group, '@NNN', or '.'."""
    out, w = [], 0
    i = 0
    multi = ("cth", "ckh", "cph", "cfh", "ch", "sh")
    while i < len(t):
        c = t[i]
        if c in ".,":
            out.append((".", w, None)); w += 1; i += 1; continue
        if c == "[":
            j = t.index("]", i)
            alts = t[i + 1:j].split(":")
            first = units_with_codes(alts[0])
            for u, _, _ in first:
                out.append((u, w, alts))
            if not first:
                out.append(("?", w, alts))
            i = j + 1; continue
        if c == "{":
            j = t.index("}", i)
            inner = t[i + 1:j]
            m = re.fullmatch(r"c(@\d+;)h", inner)
            if m:
                out.append(("{c" + m.group(1)[:-1] + "h}", w, None))
            else:
                for u, _, a in units_with_codes(inner):
                    out.append((u, w, a))
            i = j + 1; continue
        if c == "@":
            j = t.index(";", i)
            out.append((t[i:j], w, None)); i = j + 1; continue
        if c in "!%'":
            i += 1; continue
        for m_ in multi:
            if t.startswith(m_, i):
                out.append((m_, w, None)); i += len(m_); break
        else:
            out.append((c, w, None)); i += 1
    return out


def words_of(t):
    t = strip_comments(t)
    return [x for x in re.split(r"[.,]", t) if x]


def para_first(ltype, raw):
    """paragraph first line: locus type P with first char @ or * (ZL: '@P0' page-first paragraph,
    '*P0' new paragraph), or a '<%>' paragraph-start marker."""
    return (ltype[1:2] == "P" and ltype[:1] in "@*") or "<%>" in raw


def images_for(page):
    """candidate page images for a ZL page label (foldout panels map to their foldout scan)."""
    m = re.match(r"f(\d+)([rv])(\d*)", page)
    if page == "fRos":
        return sorted(p.name for p in IMG.glob("*85v-and-86r*"))
    num, side = m.group(1), m.group(2)
    exact = sorted(p.name for p in IMG.glob(f"*-f{num}{side}.jpg"))
    loose = sorted(p.name for p in IMG.glob("*.jpg") if re.search(rf"(?<!\d){num}{side}(?![0-9])", p.name))
    return exact + [x for x in loose if x not in exact]


# ------------------------------------------------------------------ crop normalisation
CANVAS = 96


def ink_mask(gray, thr=None):
    """binary ink mask of a grey crop (0..255, dark ink) using a local-background darkness map."""
    import cv2
    g = gray.astype(np.float32)
    k = 31
    bg = cv2.GaussianBlur(cv2.morphologyEx(cv2.GaussianBlur(g, (0, 0), 0.7), cv2.MORPH_CLOSE,
                                           cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), 5)
    d = np.clip((bg - g) / np.maximum(bg, 1), 0, 1)
    if thr is None:
        v = d[d > 0.02]
        thr = max(0.45 * np.percentile(v, 99.5), 0.10) if v.size else 0.2
    return d, d > thr


def normalise(mask, size=CANVAS, pad=6):
    """size-normalised binary image: ink bbox scaled (aspect kept) to fit size-2*pad, centred."""
    import cv2
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return np.zeros((size, size), np.float32)
    sub = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    h, w = sub.shape
    s = (size - 2 * pad) / max(h, w)
    nh, nw = max(1, int(round(h * s))), max(1, int(round(w * s)))
    r = cv2.resize(sub, (nw, nh), interpolation=cv2.INTER_AREA)
    out = np.zeros((size, size), np.float32)
    y0, x0 = (size - nh) // 2, (size - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = r
    return out
