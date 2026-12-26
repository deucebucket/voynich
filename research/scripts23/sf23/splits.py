"""H axis: two disjoint sets of pages.  Returns boolean unit masks (A, B)."""
import numpy as np


def _page_attr(st, key):
    """Majority value of a per-unit attribute on each page."""
    out = {}
    vals = st["meta"][key]
    for pg, v in zip(st["page"], vals):
        out.setdefault(int(pg), {}).setdefault(v, 0)
        out[int(pg)][v] += 1
    return {pg: max(c, key=c.get) for pg, c in out.items()}


def page_sets(st, H, seed=0):
    P = st["n_pages"]
    if H == "H1":
        perm = np.random.default_rng(770000 + seed).permutation(P)
        return set(perm[: P // 2].tolist()), set(perm[P // 2:].tolist())
    if H == "HB":
        size = np.bincount(st["page"], minlength=P)
        cut = int(np.searchsorted(np.cumsum(size), size.sum() / 2)) + 1
        return set(range(cut)), set(range(cut, P))
    key, a_val, b_val = {"H2": ("se", "herbal", None), "H3": ("cu", "A", "B"), "H4": ("hd", "2", "3")}[H]
    attr = _page_attr(st, key)
    A = {p for p, v in attr.items() if v == a_val}
    B = {p for p, v in attr.items() if (v == b_val if b_val is not None else (v != a_val and v is not None))}
    return A, B


def masks(st, H, seed=0):
    A, B = page_sets(st, H, seed)
    pg = st["page"]
    return np.isin(pg, list(A)), np.isin(pg, list(B))
