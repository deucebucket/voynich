#!/usr/bin/env python3
"""Round 93 step 3b (text side): candidate composites in the transcriptions.
Every ZL3b-n locus with two plain gallows adjacent inside one word (k t p f followed by k t p f), or a
gallows-like @-code (round-35 groups G1a/G1b/G2/G3), with position (paragraph-initial word, first line,
elsewhere) and the RF1b and GC (v101) lines of the same locus. -> results93/composite_text.json"""
import re, collections
import common93 as C
import common35 as C35

G = "ktpf"
G35 = {"G1a": ["@132", "@216"], "G1b": ["@133", "@196"],
       "G2": ["@134", "@139", "@148", "@155", "@162", "@176", "@181", "@191", "@194", "@200", "@245", "@246"],
       "G3": ["@137", "@146", "@149", "@151", "@156", "@159", "@161", "@165", "@167", "@168", "@176", "@177",
              "@180", "@183", "@184", "@186", "@188", "@199", "@206"]}
CODE_GROUP = {c: g for g, cs in G35.items() for c in cs}


def main():
    zl, rf, gc = C35.raw_lines(C35.ZL), C35.raw_lines(C35.RF), C35.raw_lines(C35.GC)
    rows = C.load("paragraphs.json")["rows"]
    first_lines = {r["locus"]: r["par"] for r in rows}
    out, cnt = [], collections.Counter()
    for locus, (typ, raw) in zl.items():
        text = C35.strip_comments(raw)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)        # first reading of alternatives
        words = re.split(r"[.,]", text)
        for wi, w in enumerate(words):
            plain = re.sub(r"\{[^}]*\}|@\d+;", "", w)
            hits = []
            for m in re.finditer(r"(?<![c])([%s])(?=[%s])" % (G, G), plain):
                hits.append(("adjacent_gallows", plain[m.start():m.start() + 2]))
            for m in re.finditer(r"@(\d+);", w):
                code = "@" + m.group(1)
                if code in CODE_GROUP:
                    hits.append(("at_code_" + CODE_GROUP[code], code))
            for kind, what in hits:
                pos = ("paragraph_initial_word" if (locus in first_lines and wi == 0) else
                       "first_line" if locus in first_lines else "elsewhere")
                cnt[(kind, pos)] += 1
                out.append(dict(locus=locus, word_i=wi, word=w, kind=kind, what=what, position=pos,
                                par=first_lines.get(locus), zl=raw, rf=rf.get(locus, (None, None))[1],
                                gc=gc.get(locus, (None, None))[1]))
    C.dump(C.RES / "composite_text.json", dict(
        note="text-side candidates for composite openers; confirmation is by eye (catalogue F='composite')",
        counts={f"{k}|{p}": v for (k, p), v in sorted(cnt.items())}, candidates=out))
    for k, v in sorted(cnt.items()):
        print(k, v)


if __name__ == "__main__":
    main()
