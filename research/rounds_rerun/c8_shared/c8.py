"""Shared helpers for the constraint-C8 reruns (R75r, R125r, R134r).

Nothing here computes a test statistic.  It provides, on top of lib_r10:
  * load(tid, carving, illegible): lib_r10 running-text tokens with the bifolium block `blk` (ZL $Q$B,
    fRos its own block, exactly scripts75/common75.voynich and scripts77/common77.voynich_units),
  * units(tokens, by_hand): bifolium units in manuscript order with a cell label (majority section x
    Currier, None Currier -> the section's modal language: scripts77/common77.voynich_units' rule);
    by_hand=True splits each bifolium into one unit per scribal hand (hand is page-level),
  * distinct_labelings(): how many different label vectors a bifolium-block permutation can produce
    (the exact floor of any permutation p-value in that stratum),
  * language(name, skeleton_tokens, seed): a lib_r10 language control laid on the Voynich skeleton with
    a chosen page-order seed (lib_r10.controls.lay_on_skeleton with SKELETON_SEEDS[name] = seed), so a
    control can be drawn on 30 independent seeds.
"""
import collections
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
for sub in ("", "scripts10", "scripts42", "scripts77", "scripts74", "scripts44", "scripts53", "scripts23"):
    p = str(REPO / sub) if sub else str(REPO)
    if p not in sys.path:
        sys.path.insert(0, p)

from lib_r10 import transcriptions as T, controls as K  # noqa: E402

_ZH = None


def zl_headers():
    global _ZH
    if _ZH is None:
        import common42 as C42
        _ZH = C42.zl_headers()
    return _ZH


def block_of(pg):
    d = zl_headers().get(pg)
    if d is None:
        return "Ros0" if pg == "fRos" else pg
    return f"{d.get('Q')}{d.get('B')}"


_RANK = None


def page_rank():
    """Page order of lib10 corpus 10b (voynich_all), the order scripts77/common77.voynich_units used;
    every transcription's units are ordered by it (pages lib10 lacks go last, in file order)."""
    global _RANK
    if _RANK is None:
        import lib10 as L
        _RANK = {}
        for t in L.load_corpus("voynich_all", version="10b"):
            _RANK.setdefault(t["pg"], len(_RANK))
    return _RANK


def load(tid="zl", carving="glyph", illegible="strip", spaces="split"):
    toks = T.load(tid, "running", carving, spaces, illegible)
    out = []
    for t in toks:
        t = dict(t)
        t["u"] = tuple(t["u"])
        t["blk"] = block_of(t["pg"])
        out.append(t)
    return out


def _meta(t, k):
    v = t.get(k)
    return v if v is not None else t.get("sk_" + k)


def modal_currier(tokens):
    modal = {}
    for se in {_meta(t, "se") for t in tokens}:
        cc = collections.Counter(_meta(t, "cu") for t in tokens if _meta(t, "se") == se and _meta(t, "cu"))
        modal[se] = cc.most_common(1)[0][0] if cc else "A"
    return modal


def units(tokens, by_hand=False, modal=None, page_rank=None):
    """[{"id", "toks", "cell", "hd"}] in manuscript order.  For skeleton controls the page metadata
    comes from sk_pg / sk_se / sk_cu / sk_hd (the Voynich page the control text was laid on)."""
    modal = modal or modal_currier(tokens)
    def pg_of(t):
        return t.get("sk_pg") or t["pg"]
    by_pg = collections.OrderedDict()
    for t in tokens:
        by_pg.setdefault(pg_of(t), []).append(t)
    pages = list(by_pg)
    rank = page_rank if page_rank is not None else globals()["page_rank"]()
    pages.sort(key=lambda p: rank.get(p, 10 ** 6))
    groups = collections.OrderedDict()
    for p in pages:
        tl = by_pg[p]
        key = block_of(p)
        if by_hand:
            key = (key, _meta(tl[0], "hd"))
        groups.setdefault(key, []).extend(tl)
    out = []
    for k, tl in groups.items():
        cc = collections.Counter((_meta(t, "se"), _meta(t, "cu") or modal[_meta(t, "se")]) for t in tl)
        cell = "%s_%s" % cc.most_common(1)[0][0]
        hd = collections.Counter(_meta(t, "hd") for t in tl).most_common(1)[0][0]
        out.append({"id": k if isinstance(k, str) else f"{k[0]}|h{k[1]}", "toks": tl, "cell": cell, "hd": hd})
    return out


def page_units(tokens, modal=None):
    """One unit per page (the liberal, exploratory unit)."""
    modal = modal or modal_currier(tokens)
    by_pg = collections.OrderedDict()
    for t in tokens:
        by_pg.setdefault(t.get("sk_pg") or t["pg"], []).append(t)
    out = []
    for p, tl in by_pg.items():
        cc = collections.Counter((_meta(t, "se"), _meta(t, "cu") or modal[_meta(t, "se")]) for t in tl)
        out.append({"id": p, "toks": tl, "cell": "%s_%s" % cc.most_common(1)[0][0],
                    "hd": collections.Counter(_meta(t, "hd") for t in tl).most_common(1)[0][0]})
    return out


def distinct_labelings(labels, b, n_draws=20000, seed=1):
    """Distinct label vectors reachable by scripts77/common77.block_perm_labels (Monte Carlo count),
    and the exact-permutation floor 1 / that number (2 / that number when the statistic is symmetric in
    the two labels and the groups have equal size, see `symmetric`)."""
    import random
    import common77 as C77
    rng = random.Random(seed)
    seen = set()
    for _ in range(n_draws):
        seen.add(tuple(C77.block_perm_labels(list(labels), b, rng)))
    return len(seen)


def language(name, skeleton_tokens, seed):
    """lib_r10 language control laid on the skeleton with page-order seed `seed`."""
    old = K.SKELETON_SEEDS[name]
    K.SKELETON_SEEDS[name] = seed
    try:
        return K.lay_on_skeleton(name, skeleton_tokens)
    finally:
        K.SKELETON_SEEDS[name] = old


def encrypted(skeleton_tokens, seed):
    """Substitution-encrypted Bede (key seed 1, lib_r10 convention) on page-order seed `seed`."""
    return K.encrypt(language("latin_bede", skeleton_tokens, seed))[0]


def timm(voynich_tokens, seed):
    out = K.timm([dict(t, u=list(t["u"])) for t in voynich_tokens], seed)
    for t in out:
        t["u"] = tuple(t["u"])
    return out


def shuffled(voynich_tokens, seed):
    out = K.shuffled([dict(t, u=list(t["u"])) for t in voynich_tokens], seed)
    for t in out:
        t["u"] = tuple(t["u"])
    return out
