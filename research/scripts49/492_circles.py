#!/usr/bin/env python3
"""Round 49 family G: spiral / wheel orders on the circle pages (prereg).  -> results49/circles.json
Corpus: voynich_all 10b, lt == "circle", pages with >= 2 rings.  One ring = one transcription line.
Score: nwce ratio to 30 within-page shuffles (same for every order).  Controls: PC-G (Bede on the
circle skeleton, 30 offsets, each order enciphered), Bede in correct order, 30 shuffled circle
texts, 30 Timm texts on the circle skeleton."""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common49 as M  # noqa: E402

L = M.L
sys.path.insert(0, str(M.BASE / "scripts23"))
from sf23.nulls import timm_tokens  # noqa: E402


def circle_tokens():
    v = L.load_corpus("voynich_all", version="10b")
    c = [dict(t) for t in v if t.get("lt") == "circle"]
    rings = {}
    for t in c:
        rings.setdefault(t["pg"], set()).add(t["ln"])
    c = [t for t in c if len(rings[t["pg"]]) >= 2]
    for i, t in enumerate(c):
        t["brk"] = False
        t["li"] = i == 0 or c[i - 1]["ln"] != t["ln"]
        t["lf"] = i == len(c) - 1 or c[i + 1]["ln"] != t["ln"]
        t["pi"] = i == 0 or c[i - 1]["pg"] != t["pg"]
    return c


def lay_words(skel, words):
    out = []
    for t, u in zip(skel, words):
        d = dict(t)
        d["u"], d["w"] = list(u), "".join(u)
        out.append(d)
    return out


def bede_on(skel, offset):
    words = list(M.W.WL._words("latin_bede"))
    offset %= len(words)
    words = words[offset:] + words[:offset]
    return lay_words(skel, words)


def _rot(r, phi):
    k = round(phi * len(r))
    return np.concatenate([r[k:], r[:k]])


def circle_orders(C):
    def per_page(f):
        return M._perm_from_blocks(C, [(C.pages[k], f(C.lines[k])) for k in range(len(C.pages))])

    def radial(rings):
        items = [((i + 0.5) / len(r), j, x) for j, r in enumerate(rings) for i, x in enumerate(r)]
        return np.array([x for _, _, x in sorted(items, key=lambda a: (a[0], a[1]))])

    return {
        "ring_rev": per_page(lambda R: np.concatenate(R[::-1])),
        "ccw": per_page(lambda R: np.concatenate([r[::-1] for r in R])),
        "ccw_ring_rev": per_page(lambda R: np.concatenate(R)[::-1]),
        "spiral_odd": per_page(lambda R: np.concatenate([r[::-1] if j % 2 == 1 else r for j, r in enumerate(R)])),
        "spiral_even": per_page(lambda R: np.concatenate([r[::-1] if j % 2 == 0 else r for j, r in enumerate(R)])),
        "radial": per_page(radial),
        "rot25": per_page(lambda R: np.concatenate([_rot(r, 0.25) for r in R])),
        "rot50": per_page(lambda R: np.concatenate([_rot(r, 0.50) for r in R])),
        "rot75": per_page(lambda R: np.concatenate([_rot(r, 0.75) for r in R])),
    }


def search(tokens, n_null=M.N_NULL, seed0=49200):
    C = M.Corpus(tokens)
    nw = L.null_dist(L.next_word_cond_entropy, tokens, "within_page", n_null, seed0=seed0)
    den = nw["null_mean"]
    base = C.nwce()
    sc = {o: C.nwce(p) / den for o, p in circle_orders(C).items()}
    b = min(sc, key=sc.get)
    return {"ratio_orig": base / den, "null_mean": den, "null_sd": nw["null_sd"], "z_orig": nw["z"],
            "scores": sc, "best": b, "best_ratio": sc[b], "gain": base / den - sc[b]}


def main():
    skel = circle_tokens()
    C = M.Corpus(skel)
    print("circle tokens", len(skel), "pages", len(C.pages), flush=True)
    out = {"n_tokens": len(skel), "n_pages": len(C.pages), "pages": [skel[p[0]]["pg"] for p in C.pages]}
    # ---- PC-G
    pc = {}
    names = list(circle_orders(C))
    for s in range(M.N_NULL):
        plain = M.Corpus(bede_on(skel, 7919 * s + 1))
        porders = circle_orders(plain)
        for o in names:
            ciph = M.Corpus(plain.apply(M.inverse(porders[o])))
            sc = {q: ciph.nwce(p) for q, p in circle_orders(ciph).items()}
            b = min(sc, key=sc.get)
            pc.setdefault(o, []).append(bool(b == o))
    out["pc"] = {o: float(np.mean(v)) for o, v in pc.items()}
    out["pc_pass"] = all(v >= 0.9 for v in out["pc"].values())
    print("PC-G", out["pc"], flush=True)
    # ---- Voynich, language control, nulls
    out["voynich"] = search(skel)
    out["bede"] = search(bede_on(skel, 1))
    out["shuffled"] = [search(L.shuffle_tokens(skel, "within_page", 49300 + s)) for s in range(M.N_NULL)]
    out["timm"] = [search(timm_tokens(skel, 49400 + s)) for s in range(M.N_NULL)]
    for k in ("shuffled", "timm"):
        g = np.array([r["gain"] for r in out[k]])
        out[k + "_gain"] = {"mean": float(g.mean()), "sd": float(g.std(ddof=1)), "max": float(g.max())}
    json.dump(out, open(M.RES / "circles.json", "w"), indent=1)
    print("voynich", out["voynich"]["best"], out["voynich"]["gain"], "bede", out["bede"]["best"], out["bede"]["gain"])
    print({k: out[k + "_gain"] for k in ("shuffled", "timm")})


if __name__ == "__main__":
    main()
