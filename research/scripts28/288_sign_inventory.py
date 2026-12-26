#!/usr/bin/env python3
"""Round 28 step 8 (descriptive only): symbols the scribe wrote alone (standalone single-symbol tokens).

From the ZL file (first alternative of each [a:b]): a token is "standalone" when it is one symbol under the
round-1 tokenizer (greedy longest match over cth ckh tch pch fch dch sch ch sh qo, else one EVA letter).  Each
standalone token is marked "firm" if both its neighbouring separators are '.' (or line edges) and "uncertain"
if either is ',' (ZL uncertain space), since many standalone s/y/o/l/r are probably uncertain-space splits.
Gallows on f66r get the round-28 shape class (results28/f66r_column_shapes.json).
Writes results28/sign_inventory.json.
"""
import collections
import json
import re

import common28 as C
import common_ivtff as I

MULTI = ("cth", "ckh", "tch", "pch", "fch", "dch", "sch", "ch", "sh", "qo")
KEY_PAGES = ("f57v", "f66r", "f49v", "f76r", "f75v")


def units(w):
    out, i = [], 0
    while i < len(w):
        for m in MULTI:
            if w.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(w[i]); i += 1
    return out


def main():
    zl = I.read_ivtff(C.BASE / I.SRC / "ZL3b-n.txt")
    shapes = {s["line"]: s for s in json.loads((C.R28 / "f66r_column_shapes.json").read_text())["symbols"]}
    book = collections.Counter()
    book_firm = collections.Counter()
    pages = collections.defaultdict(lambda: dict(n_tokens=0, standalone=[]))
    for loc, (lt, t) in zl.items():
        page = loc.split(".")[0]
        parts = re.split(r"([.,])", t)
        toks = []          # (word, left sep, right sep)
        for k in range(0, len(parts), 2):
            w = parts[k]
            if not w:
                continue
            left = parts[k - 1] if k > 0 else "."
            right = parts[k + 1] if k + 1 < len(parts) else "."
            toks.append((w, left, right))
        pages[page]["n_tokens"] += len(toks)
        for w, l_, r_ in toks:
            if "?" in w or not re.fullmatch(r"[a-z]+", w):
                continue
            u = units(w)
            if len(u) != 1:
                continue
            firm = l_ == "." and r_ == "."
            book[w] += 1
            if firm:
                book_firm[w] += 1
            rec = dict(locus=loc, locus_type=lt, sym=w, firm=firm)
            if page == "f66r":
                ln = int(loc.split(".")[1])
                if ln in shapes and shapes[ln].get("eye"):
                    rec["shape"] = shapes[ln]["shape"]
            pages[page]["standalone"].append(rec)
    key = {}
    for p in KEY_PAGES:
        d = pages[p]
        st = d["standalone"]
        key[p] = dict(n_tokens=d["n_tokens"], n_standalone=len(st), share=len(st) / d["n_tokens"] if d["n_tokens"] else None,
                      n_firm=sum(r["firm"] for r in st),
                      inventory_firm=dict(collections.Counter(r["sym"] for r in st if r["firm"]).most_common()),
                      inventory_uncertain=dict(collections.Counter(r["sym"] for r in st if not r["firm"]).most_common()),
                      gallows_shapes=[(r["locus"], r["sym"], r.get("shape")) for r in st if r["sym"] in ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")],
                      tokens=st)
    top_pages = sorted(((p, len(d["standalone"]), d["n_tokens"]) for p, d in pages.items()), key=lambda x: -x[1])[:15]
    alone = set(book)
    tokenizer_units = set(MULTI) | set("abcdefghijklmnopqrstuvwxyz")
    disagreements = dict(
        written_alone_but_part_of_a_tokenizer_unit={s: book[s] for s in ("q", "c", "h") if s in book},
        tokenizer_units_written_alone={s: book[s] for s in MULTI if s in book},
        tokenizer_units_never_alone=[s for s in MULTI if s not in book],
        minims={s: book.get(s, 0) for s in ("i", "n", "in", "iin")},
        note=("'i' never stands alone (only inside i/ii/iin runs, which the tokenizer splits into single i units); "
              "'qo' is one tokenizer unit but q is written alone; ch and sh stand alone (support for treating them as units); "
              "bench gallows: see tokenizer_units_written_alone"))
    out = dict(source="ledger/sources/voynich_nu_transliterations/ZL3b-n.txt; scripts28/288",
               definition="standalone = token that is one symbol under the round-1 tokenizer; firm = both separators '.', uncertain = a ',' on either side",
               book_standalone=dict(book.most_common()), book_standalone_firm=dict(book_firm.most_common()),
               n_distinct_book=len(book), n_distinct_book_firm=len(book_firm),
               pages_with_most_standalone=top_pages, key_pages=key, tokenizer_disagreements=disagreements)
    C.dump(C.R28 / "sign_inventory.json", out)
    print(len(book), len(book_firm), top_pages[:6])
    for p in KEY_PAGES:
        k = key[p]
        print(p, k["n_tokens"], k["n_standalone"], k["n_firm"], k["inventory_firm"], "| unc:", k["inventory_uncertain"])
    print(json.dumps(disagreements))


if __name__ == "__main__":
    main()
