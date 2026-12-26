"""Round 15c glue (Americas corpora).  Builds on scripts15b/w15b.py (imported, not copied): same Voynich
10b corpus truncated to 34,873, same interleaved split, same F8-off weights, same features.  Adds:
  * the Americas manifest (data15/manifest15_americas.json) to the manifest used for layout seeds
  * a 5,000-token exploratory tier ('k5') for the short OCR corpora
  * stage loaders that merge results15b (read only, old 35/41 corpora, Voynich) with results15c (new jobs)
Results go to results15c/ only."""
import json
import pathlib
import sys
import functools

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts15b"))
import w15b as W  # noqa: E402
from world import rank as K  # noqa: E402

WL, L = W.WL, W.L
R15B, R15C = W.R15B, BASE / "results15c"
R15C.mkdir(exist_ok=True)
K.RESULTS = R15C

man15 = W.load_manifest()
amer = json.load(open(BASE / "data15" / "manifest15_americas.json"))
MAN = {**man15, **{k: v for k, v in amer.items() if k not in man15}}
OLD_BASE = [n for n, m in man15.items() if not m["variant_of"]]
AM_USABLE = [n for n, m in amer.items() if m["usable"]]
AM_OCR = [n for n, m in amer.items() if m.get("ocr")]
BIBLE_AM = [n for n in AM_USABLE if n.endswith(("_nt", "_ot"))]
NONBIBLE_AM = [n for n in AM_USABLE if n not in BIBLE_AM]
FAMILY = {n: m.get("family", "") for n, m in MAN.items()}
FAMILY["latin_bede"] = FAMILY.get("latin_bede") or "Romance"
SMALL = 5000

# nt/ot of one language count as the same language (lenient control only)
for _n in AM_USABLE:
    _b = _n
    for suf in ("_nt", "_ot"):
        if _b.endswith(suf):
            _b = _b[:-3]
    K.LANGUAGE_OF.setdefault(_n, "am:" + _b)

_orig_order = W._orig_order
WL._order = functools.lru_cache(maxsize=None)(
    lambda: _orig_order() + [W.NEW] + sorted(n for n in MAN if n not in man15 and n != W.NEW))


def merged_stage(stage):
    """results15b (old corpora, Voynich) overlaid by results15c (new jobs)."""
    out = {}
    for d in (R15B, R15C):
        p = d / f"battery_{stage}.jsonl"
        if p.exists():
            for line in open(p):
                r = json.loads(line)
                if "features" in r:
                    out[tuple(r["job"])] = r
    return out


def voynich_small(i):
    v = W._voynich()
    import random
    order = list(range(len(L.groups(v, "pg"))))
    random.Random(f"voysmall:{i}").shuffle(order)
    idx, _ = WL._pages_until(v, order, 0, SMALL)
    return [v[j] for j in idx[:SMALL]]


def tokens_for(corpus, transform="none", kind="full"):
    if kind.startswith("k5"):
        if corpus == "voynich":
            return voynich_small(int(kind[2:] or 1))
        words = WL._words(corpus)[:SMALL]
        if len(words) < SMALL:
            raise ValueError(f"{corpus}: {len(words)} words < {SMALL}")
        recs = [{"w": "".join(u), "u": list(u)} for u in words]
        return L.apply_skeleton(recs, L.shuffled_skeleton(WL._skel(), 15000 + WL._order().index(corpus)))
    if kind == "mid" and corpus in AM_OCR:
        pass
    return W.tokens_for(corpus, transform, kind)
