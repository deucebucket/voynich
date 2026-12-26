#!/usr/bin/env python3
"""Round 49 positive controls (prereg PC-E, PC-A, PC-C, PC-D, PC-B).  -> results49/pc.json
Each seed rotates the control text by 7919*s + 1 words; recovery = the search's best order is
exactly the inverse of the enciphering order."""
import json
import multiprocessing as mp
import random
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common49 as M  # noqa: E402

LANGS = ["latin_bede", "italian_dante"]
SEEDS = range(M.N_NULL)
FIXED = [("A_line", "boustro_odd"), ("A_line", "rev_lines"), ("A_line", "rtl"),
         ("C_every_nth", "every5_inv"), ("C_every_nth", "every3"), ("D_column", "col_page")]


def off(s):
    return 7919 * s + 1


def job_E(args):
    lang, n, s = args
    C0 = M.Corpus(M.language(lang, off(s)))
    key = list(range(n))
    random.Random(f"pc49|{lang}|{n}|{s}").shuffle(key)
    C = M.Corpus(C0.apply(M.inverse(M.columnar_perm(C0, "page", key))))
    r = M.columnar_search(C, 4900 + s)
    ok = r["best"] == f"page|{n}" and r["best_key"] == key
    return {"lang": lang, "n": n, "seed": s, "key": key, "best": r["best"], "best_key": r["best_key"],
            "ok": bool(ok), "nwce_true": C.nwce(M.columnar_perm(C, "page", key)), "nwce_best": r["best_nwce"]}


def job_fixed(args):
    lang, s = args
    C0 = M.Corpus(M.language(lang, off(s)))
    plain = M.fixed_orders(C0)
    out = []
    for fam, rec in FIXED:
        C = M.Corpus(C0.apply(M.inverse(plain[fam][rec])))
        orders = M.fixed_orders(C)[fam]
        sc = {o: C.nwce(p) for o, p in orders.items()}
        b = min(sc, key=sc.get)
        out.append({"lang": lang, "seed": s, "family": fam, "recover": rec, "best": b, "ok": b == rec})
    return out


def job_B(args):
    lang, s, nm = args
    C = M.Corpus(M.language(lang, off(s)))
    cipher = M.Corpus(C.apply(np.arange(C.n), glyph_rev=True))
    excl = M.K.LANGUAGE_OF.get(lang, lang)
    sc = {"as_is": M.full_score(cipher.tokens, nm, excl)["D_nearest"],
          "glyph_rev": M.full_score(cipher.apply(np.arange(C.n), glyph_rev=True), nm, excl)["D_nearest"],
          "mirror": M.full_score(cipher.apply(M.order_rtl(cipher), glyph_rev=True), nm, excl)["D_nearest"]}
    b = min(sc, key=sc.get)
    return {"lang": lang, "seed": s, "D": sc, "best": b, "ok": b == "glyph_rev"}


def rate(rows, keys):
    out = {}
    for r in rows:
        k = "|".join(str(r[x]) for x in keys)
        out.setdefault(k, []).append(r["ok"])
    return {k: {"rate": float(np.mean(v)), "n": len(v)} for k, v in out.items()}


def main():
    with mp.Pool(M.N_WORKERS) as pool:
        nms = dict(zip(LANGS, pool.map(M.null_means, [M.language(l) for l in LANGS])))
        rb = pool.map(job_B, [(l, s, nms[l]) for l in LANGS for s in SEEDS])
        print("B", rate(rb, ["lang"]), flush=True)
        rf = [x for xs in pool.map(job_fixed, [(l, s) for l in LANGS for s in SEEDS]) for x in xs]
        print("fixed", rate(rf, ["family", "recover", "lang"]), flush=True)
        re_ = []
        for k, r in enumerate(pool.imap_unordered(job_E, [(l, n, s) for n in (3, 5, 7) for l in LANGS for s in SEEDS]), 1):
            re_.append(r)
            if k % 20 == 0:
                print("E", k, rate(re_, ["lang", "n"]), flush=True)
    out = {"E": {"rows": re_, "rates": rate(re_, ["lang", "n"])},
           "fixed": {"rows": rf, "rates": rate(rf, ["family", "recover", "lang"])},
           "B": {"rows": rb, "rates": rate(rb, ["lang"])}}
    allr = [v["rate"] for g in ("E", "fixed", "B") for v in out[g]["rates"].values()]
    fam_pass = {}
    for g, fams in (("E", ["E_columnar"]), ("B", ["B_glyph"])):
        fam_pass[fams[0]] = all(v["rate"] >= 0.9 for v in out[g]["rates"].values())
    for fam in ("A_line", "C_every_nth", "D_column"):
        fam_pass[fam] = all(v["rate"] >= 0.9 for k, v in out["fixed"]["rates"].items() if k.startswith(fam))
    out["family_pass"] = fam_pass
    out["min_rate"] = min(allr)
    json.dump(out, open(M.RES / "pc.json", "w"), indent=1)
    print("family_pass", fam_pass)
    for g in ("E", "fixed", "B"):
        print(g, out[g]["rates"])


if __name__ == "__main__":
    main()
