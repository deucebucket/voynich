#!/usr/bin/env python3
"""Round 111 C1: the RF1b and v101 (GC2a) codes at every bench of the round-22 reference lines.

python3 scripts111/1113_codes.py  -> results111/work/codes.json {"page|line|uidx": {"rf": .., "v101": ..}},
                                     results111/codes_tables.json (book tables at ZL ch / sh, B101 set)
RF1b: unit-by-unit difflib alignment within the line (as scripts35/354). v101: lines with the same locus and word count
(as scripts28/283); B101 = v101 characters whose rate in words holding ZL ch/sh is >= 5x their rate in words with no
bench (and >= 20 occurrences); paired in order inside a word when the counts match.
"""
import collections
import difflib
import re
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib111 as L  # noqa: E402

sys.path.insert(0, str(L.BASE / "scripts28"))
import common_ivtff as I  # noqa: E402

UNIT_RE = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z']")
BENCHES = set(L.BENCH) | set(L.BENCH_G)


def rf_lines():
    out = {}
    for line in open(L.BASE / I.SRC / "RF1b-e.txt", encoding="latin-1"):
        m = re.match(r"<(f[0-9]+[rv][0-9]*)\.([0-9a-z]+),[^>]*>\s*(.*)", line.rstrip())
        if not m:
            continue
        t = re.sub(r"<[^>]*>", "", m.group(3)).replace("{", "").replace("}", "")
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        out[(m.group(1), m.group(2))] = UNIT_RE.findall(t)
    return out


def main():
    recs, ref = L.records()
    rf = rf_lines()
    gc = I.read_ivtff(L.BASE / I.SRC / "GC2a-n.txt")
    # B101
    inb, outb = collections.Counter(), collections.Counter()
    nin = nout = 0
    pairs = {}
    for (page, line), words in ref.items():
        loc = f"{page}.{line.split(':')[-1]}"
        if loc not in gc:
            continue
        gw = I.words(gc[loc][1])
        if len(gw) != len(words):
            continue
        pairs[(page, line)] = gw
        for zw, g in zip(words, gw):
            if any(u in ("ch", "sh") for u in zw):
                inb.update(g)
                nin += len(g)
            elif not any(u in BENCHES for u in zw):
                outb.update(g)
                nout += len(g)
    B101 = sorted(c for c in inb if inb[c] >= 20 and inb[c] / nin >= 5 * max(outb[c], 0.5) / nout)
    codes = {}
    tab_rf = collections.defaultdict(collections.Counter)
    tab_gc = collections.defaultdict(collections.Counter)
    for (page, line), words in ref.items():
        flat = [u for w in words for u in w]
        ru = rf.get((page, line.split(":")[-1]))
        rmap = {}
        if ru:
            sm = difflib.SequenceMatcher(None, flat, ru, autojunk=False)
            for op, a0, a1, b0, b1 in sm.get_opcodes():
                if op == "equal" or (op == "replace" and a1 - a0 == b1 - b0):
                    for k in range(a1 - a0):
                        rmap[a0 + k] = ru[b0 + k]
        gmap = {}
        gw = pairs.get((page, line))
        k0 = 0
        for wi, zw in enumerate(words):
            if gw is not None:
                zb = [j for j, u in enumerate(zw) if u in BENCHES]
                gb = [c for c in gw[wi] if c in B101]
                if zb and len(zb) == len(gb):
                    for j, c in zip(zb, gb):
                        gmap[k0 + j] = c
            k0 += len(zw)
        for ui, u in enumerate(flat):
            if u in BENCHES or u == "@150":
                rc, gcode = rmap.get(ui, "unpaired"), gmap.get(ui, "unpaired")
                codes[f"{page}|{line}|{ui}"] = dict(rf=rc, v101=gcode)
                tab_rf[u][rc] += 1
                tab_gc[u][gcode] += 1
    L.dump(L.WORK / "codes.json", codes)
    L.dump(L.RES / "codes_tables.json", dict(B101=B101, note="reference = round-22 ZL lines on the 90 aligned pages",
                                             rf1b_at_zl={u: dict(c.most_common()) for u, c in tab_rf.items()},
                                             v101_at_zl={u: dict(c.most_common()) for u, c in tab_gc.items()}))
    print("B101", B101)
    print({u: dict(c.most_common(8)) for u, c in tab_gc.items() if u in ("ch", "sh")})
    print({u: dict(c.most_common(6)) for u, c in tab_rf.items() if u in ("ch", "sh")})


if __name__ == "__main__":
    main()
