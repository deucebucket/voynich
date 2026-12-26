#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 107 (addendum A, change 4): Culpeper entries split into punctuation clauses.
Round 62's cleaning (scripts62/621_build_culpeper.py) is repeated step for step on the EEBO-TCP XML
(data62/raw/A35381.xml, not in git; fetched by scripts62/620_fetch_culpeper.py), with punctuation
. , ; : ? ! kept as clause ends.  Check: with punctuation removed the word sequence equals
data62/culpeper_tokens.json word for word.  -> data107/culpeper_clauses.json
[{"div": id, "clauses": [[w, ...], ...]}] in entry order; digits dropped (as in lib107)."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import re, json, pathlib, collections, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = BASE / "data62" / "raw" / "A35381.xml"
if not SRC.exists():
    SRC = main_root() / "data62/raw/A35381.xml"
OUT = BASE / "data107" / "culpeper_clauses.json"
UNIT = {"pound": "℔", "pounds": "℔", "lb": "℔", "ounce": "℥", "ounces": "℥", "drachm": "ʒ", "drachms": "ʒ",
        "dram": "ʒ", "drams": "ʒ", "scruple": "℈", "scruples": "℈", "grain": "gr", "grains": "gr"}
REGIONS = {"catalogue_of_simples": "simples", "catalogue_of_compounds": "compounds"}
PUNCT = set(".,;:?!")

s = SRC.read_text(encoding="utf8")
s = re.sub(r'<g ref="char:EOLhyphen"/>\s*', "", s)
s = re.sub(r'<g ref="char:EOLunhyphen"/>', " ", s)
s = re.sub(r"<g [^>]*>[^<]*</g>", "", s)
s = re.sub(r"<note\b.*?</note>", " ", s, flags=re.S)
s = re.sub(r"<gap\b.*?</gap>", " ", s, flags=re.S)
s = re.sub(r"<gap\b[^>]*/>", " ", s)
s = s.replace("&amp;", " and ").replace("〈◊〉", " ")

seq = []   # (token, div) with punctuation tokens
stack, div_counter, region, region_depth = [], 0, None, None
for m in re.finditer(r"<[^>]+>|[^<]+", s):
    x = m.group(0)
    if x.startswith("<"):
        if x.startswith("<div"):
            div_counter += 1
            t = re.search(r'type="([^"]+)"', x)
            t = t.group(1) if t else ""
            stack.append((t, div_counter))
            if region is None and t in REGIONS:
                region, region_depth = REGIONS[t], len(stack)
        elif x.startswith("</div"):
            if stack:
                stack.pop()
            if region is not None and len(stack) < region_depth:
                region, region_depth = None, None
        continue
    if region is None:
        continue
    toks = re.findall(r"[a-z]+|\d+|[.,;:?!]", x.lower())
    if not any(not t in PUNCT for t in toks):
        # punctuation-only chunk still ends a clause
        pass
    did = stack[-1][1]
    for w in toks:
        seq.append((w if w in PUNCT else UNIT.get(w, w), did))

ref = json.load(open(BASE / "data62" / "culpeper_tokens.json"))
ref_words = [w for p in ref["pages"] for w, _ in p["words"]]
mine = [w for w, _ in seq if w not in PUNCT]
assert mine == ref_words, (len(mine), len(ref_words))
ents = collections.OrderedDict()
for w, d in seq:
    e = ents.setdefault(d, [[]])
    if w in PUNCT:
        if e[-1]:
            e.append([])
    elif not w.isdigit():
        e[-1].append(w)
out = [{"div": d, "clauses": [c for c in cl if c]} for d, cl in ents.items()]
out = [e for e in out if e["clauses"]]
json.dump(out, open(OUT, "w"), ensure_ascii=False)
cl = [len(c) for e in out for c in e["clauses"]]
print("entries", len(out), "clauses", len(cl), "median clause words", sorted(cl)[len(cl) // 2], "words", sum(cl))
