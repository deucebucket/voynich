#!/usr/bin/env python3
"""Round 35 step 4: what the other transcribers wrote at the ZL odd-glyph spots, and the reverse.

RF1b (Rene Zandbergen / F. ... EVA-extended, same @NNN numbering as ZL) is aligned to ZL unit by unit
inside each line (difflib on the unit sequences); GC2a (Glen Claston's v101 alphabet, own @NNN
numbering, so only the word at the same word index is shown, and only when both lines have the
same number of words).

Writes results35/transcribers.json:
  per_occurrence: ZL code, RF reading at that spot, GC word;
  per_code: for each ZL code, the RF readings it gets (e.g. ZL @196 -> RF @133 x4);
  rf_codes_vs_zl: for each RF @code anywhere in the book, what ZL wrote at those spots (one code
  where ZL uses several, or several where ZL uses one).
"""
import collections
import difflib
import json

import common35 as C


def units(raw):
    return [u for u, _, _ in C.units_with_codes(C.strip_comments(raw))]


def norm_unit(u):
    return u.replace("{c", "c@").replace("h}", "") if u.startswith("{c@") else u


def align(zu, ru):
    """map ZL unit index -> list of RF units"""
    sm = difflib.SequenceMatcher(a=zu, b=ru, autojunk=False)
    out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                out[i1 + k] = [ru[j1 + k]]
        elif tag == "replace":
            if i2 - i1 == j2 - j1:
                for k in range(i2 - i1):
                    out[i1 + k] = [ru[j1 + k]]
            else:
                for k in range(i1, i2):
                    out[k] = ru[j1:j2]
        elif tag == "delete":
            for k in range(i1, i2):
                out[k] = []
    return out


def main():
    zl, rf, gc = C.raw_lines(C.ZL), C.raw_lines(C.RF), C.raw_lines(C.GC)
    occ = json.loads((C.R35 / "occurrences.json").read_text())["occurrences"]
    per, per_code = [], collections.defaultdict(collections.Counter)
    cache = {}
    for o in occ:
        loc = o["locus"]
        rf_read = None
        if o["kind"] != "comment" and loc in rf:
            zu = units(zl[loc][1])
            ru = units(rf[loc][1])
            # the occurrence's unit index counts non-space units; map to the index with spaces
            body = [i for i, u in enumerate(zu) if u != "."]
            ui = body[o["unit_index"]] if o["unit_index"] is not None and o["unit_index"] < len(body) else None
            if loc not in cache:
                cache[loc] = align(zu, ru)
            if ui is not None:
                rf_read = "".join(cache[loc].get(ui, [])) or "(nothing)"
        elif o["kind"] != "comment":
            rf_read = "(line absent in RF1b)"
        per.append(dict(id=o["id"], code=o["code"], kind=o["kind"], locus=loc, para_first=o["para_first"],
                        zl_unit=o["unit"], zl_word=o["zl_word"], rf_reading=rf_read, rf_word=o["rf_word"],
                        gc_word=o["gc_word"]))
        if o["kind"] == "text" and rf_read:
            per_code[o["code"]][rf_read] += 1
    # reverse: every RF @code, what ZL has at that spot
    rev = collections.defaultdict(collections.Counter)
    rf_total = collections.Counter()
    for loc, (lt, raw) in rf.items():
        ru = units(raw)
        if not any(u.startswith("@") or u.startswith("{c@") for u in ru):
            continue
        zu = units(zl[loc][1]) if loc in zl else None
        amap = align(ru, zu) if zu else {}
        for i, u in enumerate(ru):
            if u.startswith("@") or u.startswith("{c@"):
                code = u if u.startswith("@") else u[2:-2]
                rf_total[code] += 1
                rev[code]["".join(amap.get(i, [])) or "(nothing)" if zu else "(line absent in ZL)"] += 1
    zl_total = collections.Counter(o["code"] for o in occ if o["kind"] == "text")
    C.dump(C.R35 / "transcribers.json", dict(
        note="ZL3b vs RF1b (unit-aligned) and GC2a (word index) at odd-glyph spots; scripts35/354_transcribers.py",
        per_occurrence=per,
        per_code={c: dict(zl_n=zl_total[c], rf_n_book=rf_total.get(c, 0), rf_readings_at_zl_spots=dict(v.most_common()))
                  for c, v in sorted(per_code.items(), key=lambda x: int(x[0][1:]))},
        rf_codes_vs_zl={c: dict(rf_n=rf_total[c], zl_n=zl_total.get(c, 0), zl_readings=dict(rev[c].most_common(12)))
                        for c in sorted(rf_total, key=lambda x: int(x[1:]))}))
    for c, v in sorted(per_code.items(), key=lambda x: int(x[0][1:])):
        print(c, zl_total[c], dict(v.most_common()))
    print("--- RF codes")
    for c in sorted(rf_total, key=lambda x: int(x[1:])):
        print(c, rf_total[c], "ZL n", zl_total.get(c, 0), dict(rev[c].most_common(6)))


if __name__ == "__main__":
    main()
