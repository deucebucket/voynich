#!/usr/bin/env python3
"""Round 2, step 1: build six corpora in ONE uniform format for the behavioral pass.

Uniform token record: {w: word string, u: unit list (glyphs for Voynich-family,
letters for Latin/Italian), pg: page id or null, ln: line id, li: line-initial,
lf: line-final, pi: paragraph-initial, cu: Currier label or null, se: section or null}
Corpus record: {name, tokens: [...], page_breaks: [token indices starting a new page]}

Corpora:
  voynich          ZL transliteration rebuilt from eva_words.jsonl (verified token-for-token
                   identical to round 1 corpus.json). Lines = transcription lines,
                   paragraphs marked in the source (paragraph_initial flag).
  latin            Bede, rebuilt from bede*.html with round 1's exact cleaning; lines =
                   sentences, paragraphs = <p> blocks. Truncated to ~Voynich size.
  italian          Dante, rebuilt from dante.txt with round 1's exact cleaning; lines =
                   verses, paragraphs = blank-line-separated groups (terzine).
  encrypted_latin  latin with round 1's substitution key (rand_sub seed 1) applied.
                   Behavioral features are invariant under bijective relabeling, so this
                   corpus is the pipeline sanity check: its bank must equal latin's.
  generated        Round 1's Timm-style generator (seed 8, code copied verbatim), with
                   Voynich's positional skeleton (page/line/paragraph flags) copied
                   token-by-token so only word identities differ.
  shuffled         Voynich with (word, units) pairs shuffled within each page
                   (seed 20261117); all positional metadata stays in place.
"""
import json, re, html, random, collections, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT = BASE / "data"
TARGET = 38765  # Voynich token count

corpora = {}

# ---------------- Voynich ----------------
voy_tokens = []
with open(DATA / "eva_words.jsonl") as f:
    for line in f:
        r = json.loads(line)
        w = (r.get("word") or "").strip().lower()
        if not w or not re.fullmatch(r"[a-z]+", w):
            continue
        voy_tokens.append({
            "w": w, "u": None,  # units filled by tokenizer below
            "pg": r.get("page_id"), "ln": r.get("line_id"),
            "li": bool(r.get("line_initial")), "lf": bool(r.get("line_final")),
            "pi": bool(r.get("paragraph_initial")),
            "cu": r.get("currier_language"), "se": r.get("section"),
        })

MULTI = ["cth", "ckh", "tch", "pch", "fch", "dch", "sch", "ch", "sh", "qo"]
def tokenize(word):
    glyphs, i = [], 0
    while i < len(word):
        m = next((m for m in MULTI if word.startswith(m, i)), None)
        if m:
            glyphs.append(m); i += len(m)
        else:
            glyphs.append(word[i]); i += 1
    return glyphs

for t in voy_tokens:
    t["u"] = tokenize(t["w"])
assert len(voy_tokens) == TARGET, len(voy_tokens)
r1 = [r["word"] for r in json.load(open(DATA / "corpus.json"))]
assert [t["w"] for t in voy_tokens] == r1, "rebuild diverged from round 1 corpus"

def page_breaks(tokens):
    br, prev = [], None
    for i, t in enumerate(tokens):
        if t["pg"] != prev:
            br.append(i); prev = t["pg"]
    return br

corpora["voynich"] = {"tokens": voy_tokens, "page_breaks": page_breaks(voy_tokens)}

# ---------------- Bede (Latin) ----------------
def bede_rebuild():
    ref = json.load(open(DATA / "bede_words.json"))
    tokens, line_no = [], 0
    for i in range(1, 6):
        raw = (DATA / f"bede{i}.html").read_text(errors="replace")
        raw = html.unescape(raw)
        m = re.search(r"\*\*\* START OF.*?\*\*\*", raw, re.S)
        if m: raw = raw[m.end():]
        m = re.search(r"\*\*\* END OF", raw)
        if m: raw = raw[:m.start()]
        # paragraphs: split on <p ...> boundaries, keep every segment's text
        segments = re.split(r"<p[^>]*>", raw)
        for seg in segments:
            text = re.sub(r"<[^>]+>", " ", seg)
            sentences = re.split(r"(?<=[.!?])\s+", text)
            para_first = True
            for sent in sentences:
                s = sent.lower().replace("j", "i").replace("v", "u")
                words = re.findall(r"[a-z]+", s)
                if not words:
                    continue
                line_no += 1
                for j, w in enumerate(words):
                    tokens.append({
                        "w": w, "u": list(w), "pg": None, "ln": f"bede:{line_no}",
                        "li": j == 0, "lf": j == len(words) - 1,
                        "pi": para_first and j == 0, "cu": None, "se": None})
                para_first = False
    assert [t["w"] for t in tokens] == ref, "bede rebuild diverged from round 1 word list"
    return tokens

bede_all = bede_rebuild()
# truncate to ~TARGET tokens at a line boundary
latin_tokens, n = [], 0
cur_line = None
for t in bede_all:
    if t["ln"] != cur_line and n >= TARGET:
        break
    cur_line = t["ln"]; latin_tokens.append(t); n += 1
corpora["latin"] = {"tokens": latin_tokens, "page_breaks": []}
print(f"latin: {len(latin_tokens)} tokens (bede full {len(bede_all)})")

# ---------------- Dante (Italian) ----------------
def dante_rebuild():
    ref = json.load(open(DATA / "dante_words.json"))
    raw = (DATA / "dante.txt").read_text(errors="replace")
    raw = html.unescape(raw)
    m = re.search(r"\*\*\* START OF.*?\*\*\*", raw, re.S)
    if m: raw = raw[m.end():]
    m = re.search(r"\*\*\* END OF", raw)
    if m: raw = raw[:m.start()]
    raw = raw.lower().replace("j", "i").replace("v", "u")
    tokens, line_no = [], 0
    para_first_pending = True
    for line in raw.split("\n"):
        if not line.strip():
            para_first_pending = True
            continue
        words = []
        for w in re.findall(r"[a-zàèéìòù]+", line):
            w2 = "".join(c for c in w if c in "abcdefghilmnopqrstu")
            if w2:
                words.append(w2)
        if not words:
            continue
        line_no += 1
        for j, w in enumerate(words):
            tokens.append({
                "w": w, "u": list(w), "pg": None, "ln": f"dante:{line_no}",
                "li": j == 0, "lf": j == len(words) - 1,
                "pi": para_first_pending and j == 0, "cu": None, "se": None})
        para_first_pending = False
    assert [t["w"] for t in tokens] == ref, "dante rebuild diverged from round 1 word list"
    return tokens

dante_all = dante_rebuild()
italian_tokens, n = [], 0
cur_line = None
for t in dante_all:
    if t["ln"] != cur_line and n >= TARGET:
        break
    cur_line = t["ln"]; italian_tokens.append(t); n += 1
corpora["italian"] = {"tokens": italian_tokens, "page_breaks": []}
print(f"italian: {len(italian_tokens)} tokens (dante full {len(dante_all)})")

# ---------------- Encrypted Latin (round 1 key, seed 1) ----------------
bede_full = json.load(open(DATA / "bede_words.json"))
caesar_full = json.load(open(DATA / "caesar_words.json"))
alphabet = sorted(set(c for w in bede_full for c in w) | set(c for w in caesar_full for c in w))
def rand_sub(seed):
    rng = random.Random(seed)
    p = alphabet[:]; rng.shuffle(p)
    return dict(zip(alphabet, p))
KEY = rand_sub(1)
enc_tokens = []
for t in latin_tokens:
    w = "".join(KEY[c] for c in t["w"])
    enc_tokens.append({**t, "w": w, "u": list(w)})
corpora["encrypted_latin"] = {"tokens": enc_tokens, "page_breaks": []}
print(f"encrypted_latin: {len(enc_tokens)} tokens, key seed 1")

# ---------------- Generated (round 1 Timm generator, verbatim logic) ----------------
voy_words_u = [t["u"] for t in voy_tokens]
voy_stream = [g for w in voy_words_u for g in w]
glyphs_sorted = sorted(set(voy_stream))
gfreq = collections.Counter(voy_stream)
gweighted = [g for g, _ in gfreq.most_common(15)]
gen = [list(w) for w in voy_words_u[:60]]
rng = random.Random(8)
def edit(word):
    w = list(word)
    for _ in range(rng.choice([0, 1, 1, 1, 2])):
        op = rng.choice(["sub", "ins", "del"])
        if op == "sub" and w:
            w[rng.randrange(len(w))] = rng.choice(gweighted)
        elif op == "ins" and len(w) < 10:
            w.insert(rng.randrange(len(w) + 1), rng.choice(gweighted))
        elif op == "del" and len(w) > 1:
            del w[rng.randrange(len(w))]
    return w
while len(gen) < len(voy_words_u):
    src = gen[rng.randrange(max(0, len(gen) - 40), len(gen))]
    gen.append(edit(src))
gen = gen[:len(voy_words_u)]
gen_tokens = []
for meta, u in zip(voy_tokens, gen):
    gen_tokens.append({"w": "".join(u), "u": u, "pg": meta["pg"], "ln": meta["ln"],
                       "li": meta["li"], "lf": meta["lf"], "pi": meta["pi"],
                       "cu": meta["cu"], "se": meta["se"]})
corpora["generated"] = {"tokens": gen_tokens, "page_breaks": page_breaks(gen_tokens)}
print(f"generated: {len(gen_tokens)} tokens")

# ---------------- Shuffled Voynich ----------------
shuf = [dict(t) for t in voy_tokens]
rng_s = random.Random(20261117)
pages = collections.defaultdict(list)
for i, t in enumerate(shuf):
    pages[t["pg"]].append(i)
for pg, idxs in pages.items():
    pairs = [(shuf[i]["w"], shuf[i]["u"]) for i in idxs]
    rng_s.shuffle(pairs)
    for i, (w, u) in zip(idxs, pairs):
        shuf[i]["w"], shuf[i]["u"] = w, u
corpora["shuffled"] = {"tokens": shuf, "page_breaks": page_breaks(shuf)}
print(f"shuffled: {len(shuf)} tokens")

with open(OUT / "corpora2.json", "w") as f:
    json.dump(corpora, f)
for name, c in corpora.items():
    toks = c["tokens"]
    print(f"{name}: {len(toks)} tokens, {len(set(t['w'] for t in toks))} types, "
          f"{len(set(t['ln'] for t in toks))} lines, {len(c['page_breaks'])} pages/breaks")
print("wrote data/corpora2.json")
