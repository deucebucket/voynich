#!/usr/bin/env python3
"""Round 93 step 0: paragraph table (corpus 10b + ZL raw first line) -> results93/paragraphs.json."""
import re, collections
import common93 as C
import common35 as C35
import common42 as C42

L = C.L


def main():
    toks = L.load_corpus("voynich_running", version="10b")
    zl = C35.raw_lines(C35.ZL)
    rf = C35.raw_lines(C35.RF)
    gc = C35.raw_lines(C35.GC)
    hdr = C42.zl_headers()
    pars = collections.OrderedDict()
    for t in toks:
        pars.setdefault(t["par"], []).append(t)
    per_page = collections.defaultdict(list)
    for pid, ts in pars.items():
        per_page[ts[0]["pg"]].append(pid)
    rows = []
    for order, (pid, ts) in enumerate(pars.items()):
        t0 = ts[0]
        lines = list(collections.OrderedDict.fromkeys(t["ln"] for t in ts))
        first = [t for t in ts if t["ln"] == lines[0]]
        second = [t for t in ts if t["ln"] == lines[1]] if len(lines) > 1 else []
        u = C.split_units(t0["u"])          # pch/tch/kch/fch -> gallows + ch (as round 28)
        oi = C.opener_index(u)
        locus = lines[0].replace(":", ".")
        h = hdr.get(t0["pg"], {})
        g_first_line = sum(1 for t in first for x in t["u"] if x in C.GALLOWS)
        rows.append(dict(
            par=pid, order=order, page=t0["pg"], images=C.images_for(t0["pg"]), first_line=lines[0], locus=locus,
            par_on_page=per_page[t0["pg"]].index(pid), n_par_page=len(per_page[t0["pg"]]),
            pi=t0["pi"], first_word=t0["w"], units=u, opener_i=oi, opener=(u[oi] if oi is not None else None),
            stripped=("".join(u[:oi] + u[oi + 1:]) if oi is not None else t0["w"]),
            first_word_len=len(u), units_10b=t0["u"], first_line_words=len(first), first_line_text=" ".join(t["w"] for t in first),
            first_line_gallows=g_first_line,
            line2_first_unit=(C.split_units(second[0]["u"])[0] if second else None),
            line2_gallows=(bool(second) and C.split_units(second[0]["u"])[0] in C.GALLOWS),
            n_lines=len(lines), n_words=len(ts), section=t0["se"], hand=t0["hd"], currier=t0["cu"],
            quire=h.get("Q"), bifolium=("%s%s" % (h.get("Q"), h.get("B")) if h else t0["pg"]),
            zl=zl.get(locus, (None, None))[1], rf=rf.get(locus, (None, None))[1], gc=gc.get(locus, (None, None))[1],
            zl_at_codes=re.findall(r"@\d+", (zl.get(locus, (None, ""))[1] or "")[:40]),
        ))
    C.dump(C.RES / "paragraphs.json", {"n": len(rows), "rows": rows})
    print(len(rows), collections.Counter(r["opener"] for r in rows))


if __name__ == "__main__":
    main()
