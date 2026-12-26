#!/usr/bin/env python3
"""Step 1: baseline statistics for the Voynich corpus + clean reference texts.
Also cleans Bede (medieval Latin), Caesar (Latin training), Dante (medieval Italian)
into word lists of letter tokens, saved as JSON for later steps.
"""
import json, re, html, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from vstats import summarize, unigram_entropy, bigram_conditional_entropy, positional

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT = pathlib.Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)

# ---------- clean reference texts ----------
def clean_latin_text(raw: str):
    raw = html.unescape(raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    # drop gutenberg header/footer if present
    m = re.search(r"\*\*\* START OF.*?\*\*\*", raw, re.S)
    if m: raw = raw[m.end():]
    m = re.search(r"\*\*\* END OF", raw)
    if m: raw = raw[:m.start()]
    raw = raw.lower()
    raw = raw.replace("j", "i").replace("v", "u")  # classical orthography merge
    words = re.findall(r"[a-z]+", raw)
    return [list(w) for w in words if len(w) >= 1]

bede_words = []
for i in range(1, 6):
    bede_words += clean_latin_text((DATA / f"bede{i}.html").read_text(errors="replace"))
caesar_words = clean_latin_text((DATA / "caesar.txt").read_text(errors="replace"))
dante_raw = (DATA / "dante.txt").read_text(errors="replace")
dante_raw = html.unescape(dante_raw)
m = re.search(r"\*\*\* START OF.*?\*\*\*", dante_raw, re.S)
if m: dante_raw = dante_raw[m.end():]
m = re.search(r"\*\*\* END OF", dante_raw)
if m: dante_raw = dante_raw[:m.start()]
dante_raw = dante_raw.lower().replace("j", "i").replace("v", "u")
dante_words = [list(w) for w in re.findall(r"[a-zàèéìòù]+", dante_raw)]
dante_words = [[c for c in w if c in "abcdefghilmnopqrstu"] for w in dante_words]
dante_words = [w for w in dante_words if w]

for name, ws in [("bede", bede_words), ("caesar", caesar_words), ("dante", dante_words)]:
    chars = sum(len(w) for w in ws)
    print(f"{name}: {len(ws)} words, {chars} letters")
    with open(DATA / f"{name}_words.json", "w") as f:
        json.dump(["".join(w) for w in ws], f)

# ---------- Voynich baseline ----------
corpus = json.load(open(DATA / "corpus.json"))
words = [r["glyphs"] for r in corpus]
stream = [g for w in words for g in w]
stats = summarize("voynich_full", stream, words)

# char-level (raw EVA letters) entropy for comparison with published figures
char_stream = list("".join(r["word"] for r in corpus))
stats["char_level"] = {
    "H1": round(unigram_entropy(char_stream), 3),
    "H2_cond": round(bigram_conditional_entropy(char_stream), 3),
}

# positional detail: full start/end/mid tables
start, end, mid = positional(words)
def pct(counter):
    n = sum(counter.values())
    return {k: round(100 * v / n, 2) for k, v in counter.most_common()}
stats["positional_full"] = {"start_pct": pct(start), "end_pct": pct(end), "mid_pct": pct(mid)}

# Currier A vs B
for lang in ["A", "B"]:
    sub = [r["glyphs"] for r in corpus if r["currier"] == lang]
    sstream = [g for w in sub for g in w]
    s = summarize(f"currier_{lang}", sstream, sub)
    stats[f"currier_{lang}"] = s
vocabA = set(" ".join(r["glyphs"]) for r in corpus if r["currier"] == "A")
vocabB = set(" ".join(r["glyphs"]) for r in corpus if r["currier"] == "B")
stats["currier_vocab"] = {
    "A_types": len(vocabA), "B_types": len(vocabB),
    "shared_types": len(vocabA & vocabB),
    "A_only": len(vocabA - vocabB), "B_only": len(vocabB - vocabA),
}

# word-length histogram in percent
n = len(words)
stats["word_length_pct"] = {k: round(100 * v / n, 1) for k, v in stats["word_length_dist"].items()}

# how often does the single most common word occur etc.
stats["top20_word_share_pct"] = round(100 * sum(v for _, v in stats["top20_words"]) / len(words), 2)

with open(OUT / "baseline_stats.json", "w") as f:
    json.dump(stats, f, indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in stats.items() if k not in ("positional_full",)}, indent=1, ensure_ascii=False)[:4000])
print("wrote results/baseline_stats.json")
