#!/usr/bin/env python3
"""Round 42 Part 2d: codicology from the ZL page headers ($Q quire, $B bifolium, $F leaf, $H hand).
Hands per bifolium and quire, mixed bifolia, outer/inner position, leaf-agreement test with a
within-quire permutation null, planted positive control.  Writes results42/codicology.json."""
import sys, pathlib, collections, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import common42 as C  # noqa: E402


def leaves():
    zh = C.zl_headers()
    lv = collections.OrderedDict()      # (Q, B, F) -> list of (page, hand, lang, ill)
    for p, d in zh.items():
        lv.setdefault((d["Q"], int(d["B"]), d["F"]), []).append((p, d.get("H"), d.get("L"), d.get("I")))
    return zh, lv


def leaf_hand(rows):
    hs = collections.Counter(h for _, h, _, _ in rows if h in C.HANDS)
    return hs.most_common(1)[0][0] if hs else None


def agreement(bif):
    """bif: {(Q,B): [hand_leaf1, hand_leaf2, ...]} -> (n_agree, n_pairs)"""
    a = n = 0
    for hs in bif.values():
        hs = [h for h in hs if h is not None]
        if len(hs) == 2:
            n += 1; a += hs[0] == hs[1]
    return a, n


def perm_agree(bif, n_perm=C.N_PERM, seed=C.SEED):
    rng = random.Random(seed)
    obs, n = agreement(bif)
    byq = collections.defaultdict(list)
    for (q, b), hs in bif.items():
        byq[q].append((b, hs))
    null = []
    for _ in range(n_perm):
        nb = {}
        for q, items in byq.items():
            pool = [h for _, hs in items for h in hs]
            rng.shuffle(pool)
            i = 0
            for b, hs in items:
                nb[(q, b)] = pool[i:i + len(hs)]; i += len(hs)
        null.append(agreement(nb)[0])
    null = np.array(null)
    return {"agree": obs, "pairs": n, "null_mean": float(null.mean()),
            "p_one_sided": float((1 + np.sum(null >= obs)) / (n_perm + 1))}


def main():
    zh, lv = leaves()
    bif = collections.OrderedDict()
    leaf_info = {}
    for (q, b, f), rows in lv.items():
        h = leaf_hand(rows)
        bif.setdefault((q, b), []).append(h)
        leaf_info[(q, b, f)] = {"pages": [r[0] for r in rows], "hands": [r[1] for r in rows],
                                "lang": [r[2] for r in rows], "ill": [r[3] for r in rows], "leaf_hand": h}
    quires = collections.OrderedDict()
    for (q, b, f), x in leaf_info.items():
        quires.setdefault(q, {}).setdefault(b, []).append({"leaf": f, **x})
    out = {"quires": {}, "mixed_bifolia": [], "mixed_quires": []}
    for q, bs in quires.items():
        hands_q = collections.Counter(h for b in bs.values() for lf in b for h in lf["hands"] if h)
        out["quires"][q] = {"hands_pages": dict(hands_q),
                            "bifolia": {str(b): [{"leaf": lf["leaf"], "pages": lf["pages"], "hands": lf["hands"],
                                                  "lang": lf["lang"], "ill": lf["ill"]} for lf in bl]
                                        for b, bl in sorted(bs.items())}}
        if len([h for h in hands_q if h in C.HANDS]) > 1:
            out["mixed_quires"].append(q)
        for b, bl in bs.items():
            hs = {h for lf in bl for h in lf["hands"] if h}
            if len(hs) > 1:
                out["mixed_bifolia"].append({"quire": q, "bifolium": b, "position": "outermost" if b == 1 else f"{b} from outside",
                                             "leaves": [{"leaf": lf["leaf"], "pages": lf["pages"], "hands": lf["hands"]} for lf in bl]})
    # outer vs inner per mixed quire
    out["mixed_quire_layout"] = {}
    for q in out["mixed_quires"]:
        lay = []
        for b in sorted(quires[q]):
            lay.append({"bifolium": b, "leaf_hands": [lf["leaf_hand"] for lf in quires[q][b]],
                        "page_hands": [h for lf in quires[q][b] for h in lf["hands"]]})
        out["mixed_quire_layout"][q] = lay
    out["agreement_test"] = perm_agree(bif)
    out["agreement_test_mixed_quires_only"] = perm_agree({k: v for k, v in bif.items() if k[0] in out["mixed_quires"]})
    # positive control: hands assigned per bifolium inside the mixed quires (planted), negative: per leaf
    rng = random.Random(4242)
    pos, neg = [], []
    mixed = {k: v for k, v in bif.items() if k[0] in out["mixed_quires"]}
    for r in range(100):
        pb, nb = {}, {}
        for (q, b), hs in mixed.items():
            pool = sorted({h for kk, vv in mixed.items() if kk[0] == q for h in vv if h})
            hb = rng.choice(pool)
            pb[(q, b)] = [hb] * len(hs)
            nb[(q, b)] = [rng.choice(pool) for _ in hs]
        pos.append(perm_agree(pb, n_perm=2000, seed=r)["p_one_sided"])
        neg.append(perm_agree(nb, n_perm=2000, seed=r)["p_one_sided"])
    out["controls"] = {"positive_share_p_lt_0.01": float(np.mean(np.array(pos) < 0.01)),
                       "negative_share_p_lt_0.01": float(np.mean(np.array(neg) < 0.01))}
    out["bound_order_hands"] = [{"quire": q, "hands": out["quires"][q]["hands_pages"]} for q in quires]
    C.dump("codicology.json", out)
    print("mixed quires", out["mixed_quires"])
    for m in out["mixed_bifolia"]:
        print("mixed bifolium", m["quire"], m["bifolium"], [(lf["pages"], lf["hands"]) for lf in m["leaves"]])
    print(out["agreement_test"], out["agreement_test_mixed_quires_only"], out["controls"])
    for q, lay in out["mixed_quire_layout"].items():
        print(q, [(x["bifolium"], x["page_hands"]) for x in lay])


if __name__ == "__main__":
    main()
