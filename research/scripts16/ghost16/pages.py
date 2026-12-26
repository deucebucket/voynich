"""Page inventory from the mirrored image files, leaf pairs, facing pairs, transcription."""
import collections
import json
import re
from . import config as C

_SIMPLE = re.compile(r"^f(\d+)([rv])$")


def inventory():
    """[(order, label, path)] for every image in the source folder, in binding order."""
    out = []
    for p in sorted(C.SRC.glob("*.jpg")):
        order, label = p.stem.split("-", 1)
        out.append((int(order), label, p))
    return out


def simple_pages():
    """{label: (order, folio, side, path)} for ordinary single-page images (no foldout parts)."""
    out = collections.OrderedDict()
    for order, label, path in inventory():
        m = _SIMPLE.match(label)
        if m and int(m.group(1)) not in C.FOLDOUT_FOLIOS:
            out[label] = (order, int(m.group(1)), m.group(2), path)
    return out


def rv_pairs(pages=None):
    """Recto/verso of one leaf: [(recto_label, verso_label)]."""
    pages = pages or simple_pages()
    return [(l, l[:-1] + "v") for l in pages if l.endswith("r") and l[:-1] + "v" in pages]


def facing_pairs(pages=None):
    """Openings in the CURRENT binding: [(verso_label_left, recto_label_right, folio_gap)].
    folio_gap > 1 means leaves are missing between them today (they still face each other now)."""
    pages = pages or simple_pages()
    labs = list(pages)
    out = []
    for a, b in zip(labs, labs[1:]):
        oa, fa, sa, _ = pages[a]
        ob, fb, sb, _ = pages[b]
        if sa == "v" and sb == "r" and ob == oa + 1:
            out.append((a, b, fb - fa))
    return out


def transcription():
    """{page_id: [line dicts in order]} from data/eva_lines.jsonl."""
    pg = collections.OrderedDict()
    with open(C.LINES_FILE) as f:
        for row in f:
            l = json.loads(row)
            pg.setdefault(l["page_id"], []).append(l)
    for v in pg.values():
        v.sort(key=lambda l: l["line_index"])
    return pg


def line_flags(l):
    """Uncertainty flags of one transcription line (no word content is interpreted)."""
    n = max(1, l["char_count"])
    return {
        "uncertain": bool(l["has_uncertain"]),            # contains '?' (unreadable glyph)
        "illegible": bool(l["has_illegible"]),
        "alternates": bool(l["has_alternatives"]),        # [a:b] alternative readings
        "uncertain_space": l["uncertain_spaces"] > 0,     # comma spaces
        "n_alternates": len(l["alternates"]),
        "n_uncertain_spaces": l["uncertain_spaces"],
        "n_q": l["text_raw"].count("?"),
        "char_count": n,
    }
