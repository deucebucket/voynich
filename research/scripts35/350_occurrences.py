#!/usr/bin/env python3
"""Round 35 step 0: every ZL3b odd-glyph (@NNN;) occurrence, with its line context and the parallel
RF1b and GC (v101, IVTFF 2a) readings of the same locus.

Kinds: 'text' (the code is ZL's reading), 'alt' (the code is ZL's second reading inside [a:b]),
'comment' (the code is only named in an inline comment <!...>, e.g. the non-Voynich marks on f1r).
Writes results35/occurrences.json.
"""
import re
import sys

import common35 as C


def code_units(t):
    return C.units_with_codes(C.strip_comments(t))


def word_at(words, i):
    return words[i] if words is not None and 0 <= i < len(words) else None


def main():
    zl, rf, gc = C.raw_lines(C.ZL), C.raw_lines(C.RF), C.raw_lines(C.GC)
    occ = []
    for loc, (lt, raw) in zl.items():
        page = loc.split(".")[0]
        txt = C.strip_comments(raw)
        units = C.units_with_codes(txt)
        body = [u for u in units if u[0] != "."]
        zw = C.words_of(raw)
        rw = C.words_of(rf[loc][1]) if loc in rf else None
        gw = C.words_of(gc[loc][1]) if loc in gc else None
        same_r = rw is not None and len(rw) == len(zw)
        same_g = gw is not None and len(gw) == len(zw)
        k = 0
        for ui, (u, wi, alts) in enumerate(body):
            codes = []
            if u.startswith("@"):
                codes.append((u, "text", u))
            elif u.startswith("{c@"):
                codes.append((u[2:-2], "text", u))
            if alts:
                for a in alts[1:]:
                    for m in re.finditer(r"@\d+", a):
                        if not any(c[0] == m.group(0) for c in codes) and (ui == 0 or body[ui - 1][2] is not alts):
                            codes.append((m.group(0), "alt", f"[{':'.join(alts)}]"))
            for code, kind, shown in codes:
                k += 1
                occ.append(dict(
                    id=f"{loc}#{k}", code=code, kind=kind, page=page, locus=loc, line_type=lt,
                    para_first=bool(C.para_first(lt, raw)), line_initial=ui == 0,
                    in_bench=u.startswith("{c@") or "{" in (word_at(zw, wi) or ""), unit=shown, unit_index=ui, n_units=len(body),
                    pos_frac=round((ui + 0.5) / max(1, len(body)), 3), word_index=wi,
                    zl_word=word_at(zw, wi), zl_line=raw,
                    rf_line=rf[loc][1] if loc in rf else None, rf_word=word_at(rw, wi) if same_r else None,
                    gc_line=gc[loc][1] if loc in gc else None, gc_word=word_at(gw, wi) if same_g else None,
                    images=C.images_for(page)))
        for m in re.finditer(r"<![^>]*?(@\d+);[^>]*>", raw):
            k += 1
            occ.append(dict(id=f"{loc}#{k}", code=m.group(1), kind="comment", page=page, locus=loc, line_type=lt,
                            para_first=bool(C.para_first(lt, raw)), line_initial=raw.find(m.group(0)) < 8,
                            in_bench=False, unit=m.group(0), unit_index=None, n_units=len(body),
                            pos_frac=round(len(C.strip_comments(raw[:m.start()])) / max(1, len(txt)), 3),
                            word_index=None, zl_word=None, zl_line=raw,
                            rf_line=rf[loc][1] if loc in rf else None, rf_word=None,
                            gc_line=gc[loc][1] if loc in gc else None, gc_word=None, images=C.images_for(page)))
    # codes RF1b / GC use at loci where ZL has none (the "vice versa" direction)
    extra = []
    for name, src in (("RF1b", rf),):   # GC's @NNN numbers index the v101 font, not comparable
        for loc, (lt, raw) in src.items():
            for m in re.finditer(r"@\d+;", C.strip_comments(raw)):
                if loc not in zl or "@" not in zl[loc][1]:
                    extra.append(dict(file=name, locus=loc, code=m.group(0)[:-1], line=raw,
                                      zl_line=zl[loc][1] if loc in zl else None))
    by = {}
    for o in occ:
        by.setdefault(o["code"], []).append(o["locus"])
    C.dump(C.R35 / "occurrences.json", dict(
        note="ZL3b odd-glyph occurrences with parallel RF1b / GC2a lines (scripts35/350_occurrences.py)",
        n=len(occ), n_by_kind={k: sum(o["kind"] == k for o in occ) for k in ("text", "alt", "comment")},
        n_codes=len(by), occurrences=occ, other_files_codes_where_zl_has_none=extra))
    print(len(occ), {k: sum(o["kind"] == k for o in occ) for k in ("text", "alt", "comment")}, len(by), "codes;",
          len(extra), "codes in RF1b on lines where ZL has none")
    noimg = sorted({o["page"] for o in occ if not o["images"]})
    print("pages with no image:", noimg)


if __name__ == "__main__":
    sys.exit(main())
