"""The five standard controls (README method rule 1), built under identical processing in one call.

    from lib_r10 import controls as K
    sets = K.load_set("rf", carving="glyph")      # OrderedDict name -> token list
    # voynich, latin_bede, latin_caesar, italian_dante, italian_prose,
    # latin_encrypted, timm_generated, voynich_shuffled

CONTROL CORPORA (all in the lib10 token format)
    latin_bede, latin_caesar, italian_dante, italian_prose
        the data10 texts (data10/full_texts10.json), first N words in natural order, laid on the
        Voynich page/line skeleton with the pages in a seeded order (lib10.apply_skeleton +
        lib10.shuffled_skeleton, seeds 10101-10104, exactly scripts10/01_build_corpora10.py's rule).
        skeleton="match" (default) uses the skeleton of the Voynich tokens of THIS call, so every
        control has exactly the Voynich token count and line/page layout (method rule 5).
        skeleton="data10" returns the data10 corpora verbatim (old round-10 skeleton, N = 34,873).
        test_controls proves that "match" on the round-10 skeleton reproduces data10 byte for byte.
    latin_encrypted
        monoalphabetic substitution of latin_bede's letters: lib10.substitution_encrypt(bede, seed=1)
        (key = seeded shuffle of the sorted letter alphabet; the key is in manifest_r10.json).
        Same convention as corpora2 and scripts102/lib102.py.
    timm_generated
        the repo's Timm-style self-citation generator (scripts23/sf23/nulls.timm_tokens, the round-1
        scripts2/10_build_corpora2.py logic), seed 8, on the Voynich tokens of this call: same page /
        line / paragraph skeleton and metadata, units drawn from that carving's 15 commonest units.
    voynich_shuffled
        lib10.shuffle_tokens(voynich, "within_page", 20261117): words permuted inside each page.

Language controls carry the Voynich skeleton page's metadata as sk_pg, sk_cu, sk_hd, sk_se (the page
whose shape they were laid on), so strata.select() can cut a control to the same pages-shape as a
Voynich stratum.  Their own cu/hd/se stay None (they have no Currier language or hand).

CARVING POLICY.  The carving of the call is applied to the Voynich-derived corpora (voynich, its
shuffle, the Timm fake generated from its units).  Language controls and the encrypted Latin keep
letter units unless carve_controls=True, which runs the same carving function over their letter
strings too (literally identical processing; the EVA multigraphs then fire on Latin 'ch', 'sh', ...).

Natural segmentation: seg="natural" swaps the controls' natural pages/lines into pg/ln/li/lf/pi
(lib10 rule); the Voynich-derived corpora are unchanged.
"""
import collections
import functools
import hashlib
import importlib
import json
import sys

from . import paths
from . import carvings as C
from . import transcriptions as T

LANGUAGE = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose")
DERIVED = ("latin_encrypted", "timm_generated", "voynich_shuffled")
ALL_CONTROLS = LANGUAGE + DERIVED
SET_ORDER = ("voynich",) + ALL_CONTROLS
SKELETON_SEEDS = {"latin_bede": 10101, "latin_caesar": 10102, "italian_dante": 10103, "italian_prose": 10104}
ENCRYPT_SEED = 1
TIMM_SEED = 8
SHUFFLE_SEED = 20261117
SHUFFLE_KIND = "within_page"
EXPECTED = {
    "latin_bede": "natural language (Latin): no Voynich-specific structure; letters, real word order",
    "latin_caesar": "natural language (Latin), second author",
    "italian_dante": "natural language (Italian verse)",
    "italian_prose": "natural language (Italian prose, Decameron)",
    "latin_encrypted": "Bede under a letter substitution: word-level statistics identical to Bede, "
                       "letter identities changed",
    "timm_generated": "self-citation fake on the Voynich skeleton: local copying, no long-range order, "
                      "no paragraph/line vocabulary",
    "voynich_shuffled": "Voynich words permuted within each page: page vocabulary kept, all order "
                        "inside the page destroyed (the own-shuffle null shape)",
}


def _timm():
    p = str(paths.BASE / "scripts23")
    if p not in sys.path:
        sys.path.insert(0, p)
    return importlib.import_module("sf23.nulls").timm_tokens


@functools.lru_cache(maxsize=None)
def _full_records(name):
    """Word records of a full control text, in order (scripts10/01_build_corpora10.py Collector.records)."""
    L = paths.ensure_lib10()
    recs = []
    for k, ln in enumerate(L.load_full_text(name)):
        n = len(ln["w"])
        for j, w in enumerate(ln["w"]):
            recs.append({"w": w, "u": list(w), "npg": ln["pg"], "nln": f"n{k + 1}",
                         "nli": j == 0, "nlf": j == n - 1, "npi": ln["pi"] and j == 0})
    return tuple(recs)


def lay_on_skeleton(name, skeleton_tokens):
    """A language control laid on the page/line skeleton of `skeleton_tokens` (same token count),
    pages in the seeded order of SKELETON_SEEDS[name].  Each token also gets sk_pg/sk_cu/sk_hd/sk_se from
    the skeleton page it sits on."""
    L = paths.ensure_lib10()
    skel = L.skeleton_of(skeleton_tokens)
    n = sum(nw for p in skel for nw, _ in p["lines"])
    recs = _full_records(name)
    if len(recs) < n:
        raise ValueError(f"{name}: full text has {len(recs)} words, skeleton needs {n}")
    order = L.shuffled_skeleton(skel, SKELETON_SEEDS[name])
    toks = L.apply_skeleton([dict(r) for r in recs[:n]], order)
    toks[-1]["nlf"] = True
    meta = {}
    for t in skeleton_tokens:
        meta.setdefault(t["pg"], (t.get("cu"), t.get("hd"), t.get("se")))
    k = 0
    for p, page in enumerate(order):
        cnt = sum(nw for nw, _ in page["lines"])
        cu, hd, se = meta.get(page["pg"], (None, None, None))
        for t in toks[k:k + cnt]:
            t["sk_pg"], t["sk_cu"], t["sk_hd"], t["sk_se"] = page["pg"], cu, hd, se
        k += cnt
    return toks


def _natural(toks):
    out = []
    for t in toks:
        t = dict(t)
        if "npg" in t:
            t["pg"], t["ln"], t["li"], t["lf"], t["pi"] = t["npg"], t["nln"], t["nli"], t["nlf"], t["npi"]
        out.append(t)
    return out


def encrypt(tokens, seed=ENCRYPT_SEED):
    """(tokens, key): lib10.substitution_encrypt over the units of `tokens`."""
    L = paths.ensure_lib10()
    return L.substitution_encrypt(tokens, seed=seed)


def timm(voynich_tokens, seed=TIMM_SEED):
    return _timm()(voynich_tokens, seed)


def shuffled(voynich_tokens, seed=SHUFFLE_SEED):
    return paths.ensure_lib10().shuffle_tokens(voynich_tokens, SHUFFLE_KIND, seed)


def load_set(transcription="lib10", carving="glyph", spaces="split", view="running", illegible="drop",
             skeleton="match", carve_controls=False, seg="pseudo", include=SET_ORDER, voynich=None):
    """One call, every standard control under identical processing.  Returns an OrderedDict
    name -> token list in SET_ORDER ("voynich" first).  `voynich` may pass pre-built Voynich tokens
    (e.g. a stratum); otherwise transcriptions.load(...) builds them."""
    L = paths.ensure_lib10()
    if skeleton not in ("match", "data10"):
        raise ValueError("skeleton must be 'match' or 'data10'")
    if seg not in ("pseudo", "natural"):
        raise ValueError("seg must be 'pseudo' or 'natural'")
    alphabet = T.alphabet_of(transcription)
    voy = voynich if voynich is not None else T.load(transcription, view, carving, spaces, illegible)
    out = collections.OrderedDict()
    lang = {}
    for name in LANGUAGE:
        if name in include or ("latin_encrypted" in include and name == "latin_bede"):
            lang[name] = (L.load_corpus(name) if skeleton == "data10" else lay_on_skeleton(name, voy))
    for name in SET_ORDER:
        if name not in include:
            continue
        if name == "voynich":
            toks = [dict(t) for t in voy]
        elif name in LANGUAGE:
            toks = lang[name]
        elif name == "latin_encrypted":
            toks = encrypt(lang["latin_bede"])[0]
        elif name == "timm_generated":
            toks = timm(voy)
        elif name == "voynich_shuffled":
            toks = shuffled(voy)
        else:
            raise KeyError(name)
        if name in LANGUAGE or name == "latin_encrypted":
            if carve_controls:
                toks = [dict(t, u=C.carve(t["w"], carving, "eva") if carving != "raw" else list(t["w"]))
                        for t in toks]
            if seg == "natural":
                toks = _natural(toks)
        out[name] = [_finalize(t, name) for t in toks]
    return out


def _finalize(t, name):
    """Same keys on every corpus; `src` names the corpus."""
    t = dict(t)
    for k in ("cu", "hd", "se"):
        t.setdefault(k, None)
    t["src"] = name
    return t


def describe_set(sets):
    """Token count, types, unit inventory and the expected behaviour of each corpus in a set."""
    rows = collections.OrderedDict()
    for name, toks in sets.items():
        rows[name] = {"tokens": len(toks), "types": len({t["w"] for t in toks}),
                      "units": len({u for t in toks for u in (t["u"] or ())}),
                      "pages": len({t["pg"] for t in toks}),
                      "expected": EXPECTED.get(name, "the text under test")}
    return rows


def digest(tokens, keys=("w", "u", "pg", "ln", "li", "lf", "pi", "brk")):
    """sha256 of a token list's core fields (to check that a rebuild is identical)."""
    h = hashlib.sha256()
    for t in tokens:
        h.update(json.dumps([t.get(k) for k in keys], ensure_ascii=False, separators=(",", ":")).encode())
    return h.hexdigest()


# ------------------------------------------------------------------ stored corpora (data_r10/)
def load_stored(name):
    """A corpus from data_r10/controls_r10.json (built by python3 -m lib_r10.build_controls).
    Names: latin_encrypted, timm_generated, voynich_shuffled.  Same file format as data10/corpora10b.json."""
    if not paths.CONTROLS_FILE.exists():
        raise FileNotFoundError(f"{paths.CONTROLS_FILE} missing: run python3 -m lib_r10.build_controls")
    with open(paths.CONTROLS_FILE) as f:
        return [dict(t) for t in json.load(f)["corpora"][name]["tokens"]]
