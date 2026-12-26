#!/usr/bin/env python3
"""Build results15b/corpora/kaqchikel_annals.json (flat list of words, each a list of units) from the
Gaskell-Bowern 2022 text file in ledger/sources/naibbe_2025_github/.  One unit per character
(NFC, lowercase); the colonial digits 4 and 9 and the letters epsilon and c-cedilla are ordinary
letters of this orthography; tokens that are only digits (verse numbers) and punctuation are dropped;
end-of-line hyphens join the word, other hyphens are deleted."""
import glob
import json
import pathlib
import re
import unicodedata

BASE = pathlib.Path(__file__).resolve().parent.parent
SRC = glob.glob(str(BASE / "ledger/sources/naibbe_2025_github/*/figure_utils/gaskell_bowern_2022/data/meaningful/texts/"
                    "Historical - Mayan (Kaqchikel) - Literary - Annals of the Cakchiquels.txt"))[0]
t = unicodedata.normalize("NFC", open(SRC, encoding="utf-8").read().lower())
t = re.sub(r"-\n\s*", "", t)
words, dropped = [], 0
for raw in t.split():
    w = "".join(c for c in raw if c.isalnum() or c in "ε")
    if not w or w.isdigit() or not any(c.isalpha() for c in w):
        dropped += 1
        continue
    words.append(list(w))
out = BASE / "results15b" / "corpora"
out.mkdir(parents=True, exist_ok=True)
json.dump(words, open(out / "kaqchikel_annals.json", "w", encoding="utf-8"), ensure_ascii=False)
units = sorted({u for w in words for u in w})
info = {"source_file": pathlib.Path(SRC).name, "tokens": len(words), "types": len({tuple(w) for w in words}), "units": units,
        "dropped": dropped, "mean_len": sum(map(len, words)) / len(words),
        "licence": "repository MIT (greshko-naibbe-cipher); the 16th-c. text is old and public domain; edition: Gaskell & Bowern 2022 data file",
        "sample": " ".join("".join(w) for w in words[300:312])}
json.dump(info, open(out / "kaqchikel_annals.info.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(info)
