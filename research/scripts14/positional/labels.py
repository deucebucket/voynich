"""Test 2b: do label words recur in the running text of the same or adjacent pages?

Statistic (over label tokens on pages with text on the page or a neighbouring page):
    same      share whose word type occurs in the text of the same page
    adj       share whose word type occurs in the text of the same or a neighbouring page
    *_rare    the same, label tokens restricted to types with corpus count <= 3
Null: the label sets are permuted among label-bearing pages (inside one section when
`within_section`), N_PERM times.  Page order is the order of first appearance.
"""
import random
from collections import Counter, defaultdict

import numpy as np

from .common import page_order
from .criteria import N_PERM, SEED0


def _prepare(tokens, text_types):
    order = page_order(tokens)
    text, labels, sect = defaultdict(set), defaultdict(list), {}
    for t in tokens:
        p = order[t["pg"]]
        sect[p] = t.get("se")
        if t["lt"] == "label":
            labels[p].append(t["w"])
        elif t["lt"] in text_types:
            text[p].add(t["w"])
    return text, labels, sect, Counter(t["w"] for t in tokens)


def _near(text, p):
    return text.get(p, set()) | text.get(p - 1, set()) | text.get(p + 1, set())


def _score(text, labels, counts):
    n = same = adj = nr = same_r = adj_r = 0
    for p, words in labels.items():
        here, near = text.get(p, set()), _near(text, p)
        for w in words:
            rare = counts[w] <= 3
            n += 1
            nr += rare
            s, a = w in here, w in near
            same += s
            adj += a
            same_r += s and rare
            adj_r += a and rare
    return {"same": same / n, "adj": adj / n, "same_rare": same_r / max(nr, 1),
            "adj_rare": adj_r / max(nr, 1), "n": float(n), "n_rare": float(nr)}


def label_match(tokens, text_types=("paragraph",), within_section=True, n_perm=N_PERM, seed0=SEED0):
    text, labels, sect, counts = _prepare(tokens, text_types)
    # only label pages with text on the page or next to it; fixed for real and null
    labels = {p: ws for p, ws in labels.items() if _near(text, p)}
    real = _score(text, labels, counts)
    pages = sorted(labels)
    groups = defaultdict(list)
    for p in pages:
        groups[sect[p] if within_section else None].append(p)
    rows = []
    for s in range(n_perm):
        rng = random.Random(seed0 + s)
        perm = {}
        for g in groups.values():
            src = g[:]
            rng.shuffle(src)
            for dst, sr in zip(g, src):
                perm[dst] = labels[sr]
        rows.append(_score(text, perm, counts))
    out = {}
    for k, rv in real.items():
        vals = np.array([r[k] for r in rows])
        sd = float(vals.std(ddof=1))
        out[k] = {"real": rv, "null_mean": float(vals.mean()), "null_sd": sd,
                  "z": (rv - float(vals.mean())) / sd if sd > 1e-12 else None,
                  "p_ge": float((vals >= rv).mean()), "n_perm": n_perm}
    out["label_pages"] = len(pages)
    out["within_section"] = within_section
    out["text_types"] = list(text_types)
    return out


def matches(tokens, text_types=("paragraph",)):
    """The label tokens of rare types (count <= 3) that recur in same-page text.
    Listed as strings only; no meaning is implied."""
    text, labels, _, counts = _prepare(tokens, text_types)
    order = {v: k for k, v in page_order(tokens).items()}
    return [{"page": order[p], "word": w, "corpus_count": counts[w]}
            for p in sorted(labels) for w in labels[p]
            if counts[w] <= 3 and w in text.get(p, set())]
