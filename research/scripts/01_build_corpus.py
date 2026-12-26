#!/usr/bin/env python3
"""Build a clean word-level corpus from the Ched-ai/voynich-eva ZL transliteration.
Outputs corpus.json: list of {word, glyphs, page, line_id, currier, hand, section}
plus prints verification counts.
EVA glyph tokenizer: greedy longest match over known multi-letter glyphs.
"""
import json, re, collections, pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"

MULTI = ["cth", "ckh", "tch", "pch", "fch", "dch", "sch", "ch", "sh", "qo"]

def tokenize(word: str):
    glyphs, i = [], 0
    while i < len(word):
        matched = None
        for m in MULTI:
            if word.startswith(m, i):
                matched = m
                break
        if matched:
            glyphs.append(matched)
            i += len(matched)
        else:
            glyphs.append(word[i])
            i += 1
    return glyphs

rows = []
raw_chars = collections.Counter()
skipped = 0
with open(DATA / "eva_words.jsonl") as f:
    for line in f:
        r = json.loads(line)
        w = (r.get("word") or "").strip().lower()
        if not w:
            skipped += 1
            continue
        raw_chars.update(w)
        if not re.fullmatch(r"[a-z]+", w):
            skipped += 1
            continue
        rows.append({
            "word": w,
            "glyphs": tokenize(w),
            "page": r.get("page_id"),
            "line_id": r.get("line_id"),
            "currier": r.get("currier_language"),
            "hand": r.get("hand"),
            "section": r.get("section"),
            "line_initial": bool(r.get("line_initial")),
            "line_final": bool(r.get("line_final")),
        })

total_glyphs = sum(len(r["glyphs"]) for r in rows)
total_chars = sum(len(r["word"]) for r in rows)
print(f"word tokens kept: {len(rows)}  (skipped {skipped})")
print(f"total EVA chars: {total_chars}")
print(f"total glyphs (tokenized): {total_glyphs}")
print(f"unique word types: {len(set(r['word'] for r in rows))}")
print(f"unique glyph types: {len(set(g for r in rows for g in r['glyphs']))}")
print("raw char inventory:", dict(sorted(raw_chars.items())))
print("currier counts:", collections.Counter(r["currier"] for r in rows))
print("hand counts:", collections.Counter(r["hand"] for r in rows))
print("section counts:", collections.Counter(r["section"] for r in rows))
print("pages:", len(set(r["page"] for r in rows)))

with open(DATA / "corpus.json", "w") as f:
    json.dump(rows, f)
print("wrote data/corpus.json")
