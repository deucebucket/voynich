#!/usr/bin/env python3
"""Round 38: tokenize Celsus (data38/raw) -> data38/celsus_tokens.json.

Compact format: {"chapters": [{pg, book, se, words}]}; common38.celsus_raw() expands it to lib10
tokens (w, u = letters, pg, ln = consecutive 10-token pseudo-lines, li, lf, pi, brk, se).
  pg  = chapter "c<book>.<chapter>"  (text before chapter 1 of a book = chapter 0)
  se  = "recipe" for books 5 and 6, "other" for books 1-4, 7, 8  (prereg: fixed by book)
Weight tokens keep their own string here (p. -> "p.", denarius sign -> "𐆖");
the marker substitution is done in common38.celsus_marked() so the raw stream stays inspectable.
"""
import html
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data38" / "raw"
OUT = BASE / "data38" / "celsus_tokens.json"
LINE = 10
DEN = "\U00010196"

A_DROP = re.compile(r'<A\s+(CLASS="(sec|subsec|chapter|ref|note|comment)"|ID="p\d+"|HREF=)[^>]*>.*?</A>',
                    re.S | re.I)
CHAP = re.compile(r'<A\s+CLASS="chapter"\s+NAME="(\d+)"', re.I)


def clean(h):
    h = A_DROP.sub(" ", h)
    h = re.sub(r"<[^>]+>", " ", h)
    h = html.unescape(h).replace("⁠", "")
    h = h.replace("JJJ", " ")
    return h


def words(text):
    text = text.lower()
    text = text.replace(DEN, f" {DEN} ")
    out = []
    for raw in re.findall(r"[a-z]+\.?|" + DEN + r"|=|—", text):
        if raw.endswith("."):
            out.append("p." if raw == "p." else raw[:-1])
        else:
            out.append(raw)
    return [w for w in out if w]


def main():
    toks = []
    stats = {}
    for b in range(1, 9):
        h = (RAW / f"celsus_{b}.html").read_text(encoding="utf-8", errors="replace")
        h = re.split(r'<HR\s+CLASS="(endnotes|start)"', h, flags=re.I)[0]
        # body starts at the first Latin paragraph after the header table; take text after </H1>/<BODY>
        m = re.search(r"<BODY[^>]*>", h, re.I)
        h = h[m.end():] if m else h
        parts = CHAP.split(h)
        chunks = [("0", parts[0])] + [(parts[i], parts[i + 1]) for i in range(1, len(parts), 2)]
        nb = 0
        for ch, body in chunks:
            ws = words(clean(body))
            if ch == "0":
                # drop the LacusCurtius page header: text starts after "de medicina [p] liber <roman>"
                j = next(k for k in range(len(ws) - 1) if ws[k] == "de" and ws[k + 1] == "medicina")
                k = ws.index("liber", j)
                ws = ws[k + 2:]
            pg = f"c{b}.{ch}"
            toks.append({"pg": pg, "book": b, "se": "recipe" if b in (5, 6) else "other", "words": ws})
            nb += len(ws)
        stats[b] = nb
    OUT.write_text(json.dumps({"source": "Celsus, De medicina, Marx 1915 via LacusCurtius (public domain)",
                               "line_len": LINE, "tokens_per_book": stats, "chapters": toks},
                              ensure_ascii=False))
    print(stats, sum(len(c["words"]) for c in toks))


if __name__ == "__main__":
    main()
