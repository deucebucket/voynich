#!/usr/bin/env python3
"""Round 44 shared code (prereg scripts44/PREREG44_LM_TRANSFER.md): corpora, symbol streams,
folds, an interpolated Kneser-Ney n-gram model, a small CPU transformer, training and scoring.

CPU only: CUDA is hidden before torch is imported.  Nothing here calls a server.

Symbol stream.  A corpus is a list of words, each a list of units.  Units are recoded by their
own frequency rank in that corpus: id 0 = word boundary, ids 1..62 = the 62 most frequent units
(rank order), id 63 = every rarer unit (OTHER).  The stream is  w1 _ w2 _ w3 _ ...  (one
boundary after every word; lines and pages are not marked).
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections
import json
import math
import pathlib
import random
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results44"
CACHE = RES / "cache"          # not committed (rebuildable)
V = 64                          # 0 boundary, 1..62 ranks, 63 OTHER
BND = 0
OTHER = 63
SEED = 44

# ------------------------------------------------------------------ corpora
POOL15 = BASE / "data15" / "corpora"
PART1_LANGS = {                 # name -> (source, family)
    "latin_bede": ("full:latin_bede", "Italic"),
    "italian_dante": ("full:italian_dante", "Italic"),
    "hebrew": ("pool:hebrew_biblical", "Semitic"),
    "arabic": ("pool:arabic_quran", "Semitic"),
    "greek": ("pool:greek_nt", "Hellenic"),
    "german": ("pool:german_luther", "Germanic"),
    "turkish": ("pool:turkish_bible", "Turkic"),
    "nahuatl": ("pool:nahuatl_nt", "Uto-Aztecan"),
    "quechua": ("pool:quechua_south_bolivian_nt", "Quechuan"),
    "chinese_pinyin": ("pool:chinese_classical", "Sinitic"),
}
SOURCES = {                     # part 2 pretraining languages -> (source, family)
    "latin": ("full:latin_caesar", "Italic"),
    "italian": ("full:italian_prose", "Italic"),
    "hebrew": ("pool:hebrew_biblical", "Semitic"),
    "arabic": ("pool:arabic_quran", "Semitic"),
    "greek": ("pool:greek_nt", "Hellenic"),
    "nahuatl": ("pool:nahuatl_nt", "Uto-Aztecan"),
    "quechua": ("pool:quechua_south_bolivian_nt", "Quechuan"),
    "chinese_pinyin": ("pool:chinese_classical", "Sinitic"),
}
# Deviation D4 (CPU shared with other sessions): german and turkish dropped from the Part 2
# sources (they stay in Part 1); the issue's named languages are all kept.
DROPPED_SOURCES = {"german": ("pool:german_luther", "Germanic"), "turkish": ("pool:turkish_bible", "Turkic")}
# Deviation D7 (CPU): enc_quechua dropped as a Part 2 target (quechua stays a source); the
# positive-control gate uses enc_latin and enc_nahuatl.
TARGETS = ["voynich", "enc_latin", "enc_nahuatl", "voynich_shuffled", "timm", "noise"]
OWN_FAMILY = {"enc_latin": ["latin", "italian"], "enc_nahuatl": ["nahuatl"]}
PART1 = ["voynich", "voynich_shuffled", "timm", "noise", "enc_latin"] + list(PART1_LANGS)

_RARE = re.compile(r"(@\d+;|')")


def tokenize_r1(word):
    """Round-1 glyph tokenizer (lib10.MULTI, no cph/cfh units) on a corpus-10b word; ZL rare
    codes '@nnn;' and the apostrophe stay single units as in 10b."""
    out = []
    for part in _RARE.split(word):
        if not part:
            continue
        if part[0] == "@":
            out.append(part[:-1])
        elif part == "'":
            out.append(part)
        else:
            out.extend(L._greedy(part, L.MULTI))
    return out


def voynich_tokens():
    toks = L.load_corpus("voynich_running", version="10b")
    for t in toks:
        t["u"] = tokenize_r1(t["w"])
    return [t for t in toks if t["u"]]


def _load_words(src):
    kind, name = src.split(":", 1)
    if kind == "pool":
        return [list(w) for w in json.load(open(POOL15 / (name + ".json")))]
    words = []
    for line in L.load_full_text(name):
        for w in line["w"]:
            w = re.sub(r"[^a-z]", "", w.lower())
            if w:
                words.append(list(w))
    return words


def size_match(words, n_units):
    out, n = [], 0
    for w in words:
        if n >= n_units:
            break
        out.append(w)
        n += len(w)
    if n < n_units:
        raise ValueError("corpus too small: %d < %d units" % (n, n_units))
    return out


def encipher(words, seed):
    alpha = sorted({g for w in words for g in w})
    perm = alpha[:]
    random.Random(seed).shuffle(perm)
    key = dict(zip(alpha, perm))
    return [[key[g] for g in w] for w in words]


def page_lengths(vtoks):
    return [len(ix) for ix in L.groups(vtoks, "pg")]


def shuffle_within_pages(words, plens, seed):
    """Permute words inside consecutive pseudo-pages of the given lengths (cycled)."""
    rng = random.Random(seed)
    out, i, k = [], 0, 0
    while i < len(words):
        n = plens[k % len(plens)]
        blk = words[i:i + n]
        rng.shuffle(blk)
        out += blk
        i += n
        k += 1
    return out


def noise_words(vwords, seed):
    """Negative control: Voynich word lengths, units drawn i.i.d. from the Voynich unit
    frequencies (no structure beyond unigram frequencies and word length)."""
    c = collections.Counter(g for w in vwords for g in w)
    units, wts = zip(*c.items())
    rng = random.Random(seed)
    return [rng.choices(units, wts, k=len(w)) for w in vwords]


_MEMO = {}


def build_all():
    """Every round-44 corpus as {name: [[unit,...], ...]}; cached in results44/cache/."""
    if "C" in _MEMO:
        return _MEMO["C"]
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "corpora44.json"
    if f.exists():
        _MEMO["C"] = json.load(open(f))
        return _MEMO["C"]
    vt = voynich_tokens()
    vw = [t["u"] for t in vt]
    nu = sum(len(w) for w in vw)
    plens = page_lengths(vt)
    C = {"voynich": vw}
    sh = L.shuffle_tokens(vt, "within_page", SEED)
    C["voynich_shuffled"] = [t["u"] for t in sh]
    from sf23.nulls import timm_tokens
    C["timm"] = [list(t["u"]) for t in timm_tokens(vt, 8)]
    C["noise"] = noise_words(vw, SEED)
    for name, (src, _) in PART1_LANGS.items():
        C[name] = size_match(_load_words(src), nu)
    C["enc_latin"] = encipher(C["latin_bede"], 1)
    C["enc_nahuatl"] = encipher(size_match(_load_words("pool:nahuatl_guerrero_nt"), nu), 1)
    C["enc_quechua"] = encipher(size_match(_load_words("pool:quechua_cajamarca_nt"), nu), 1)
    for name, (src, _) in SOURCES.items():
        C["src_" + name] = size_match(_load_words(src), nu)
    meta = {"voynich_units": nu, "page_lengths": plens}
    json.dump(C, open(f, "w"))
    json.dump(meta, open(CACHE / "meta44.json", "w"))
    return C


def load_meta():
    return json.load(open(CACHE / "meta44.json"))


# ------------------------------------------------------------------ streams
def rank_map(words):
    c = collections.Counter(g for w in words for g in w)
    order = [g for g, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))]
    return {g: (i + 1 if i < 62 else OTHER) for i, g in enumerate(order)}


def to_stream(words, rmap=None):
    rmap = rmap or rank_map(words)
    s = []
    for w in words:
        s.extend(rmap[g] for g in w)
        s.append(BND)
    return np.array(s, dtype=np.int64)


def blocks(words, k):
    n = len(words)
    cut = [round(i * n / k) for i in range(k + 1)]
    return [words[cut[i]:cut[i + 1]] for i in range(k)]


def fold_split(words, f, k=10):
    """Part 1: test = block f, val = first half of block f+1, train = the rest (rank map from
    the whole corpus, which is a fixed recoding and carries no test information beyond ranks)."""
    rmap = rank_map(words)
    bl = blocks(words, k)
    test = bl[f]
    nb = bl[(f + 1) % k]
    val = nb[:len(nb) // 2]
    train = []
    for i, b in enumerate(bl):
        if i == f:
            continue
        train += (nb[len(nb) // 2:] if i == (f + 1) % k else b)
    return to_stream(train, rmap), to_stream(val, rmap), to_stream(test, rmap)


def transfer_split(words, seed, nblk=40, n_ft=6, n_val=2, n_test=10):
    rmap = rank_map(words)
    bl = blocks(words, nblk)
    order = list(range(nblk))
    random.Random(1000 + seed).shuffle(order)
    take = lambda ix: [w for i in sorted(ix) for w in bl[i]]
    ft = order[:n_ft]
    va = order[n_ft:n_ft + n_val]
    te = order[n_ft + n_val:n_ft + n_val + n_test]
    return to_stream(take(ft), rmap), to_stream(take(va), rmap), to_stream(take(te), rmap)


# ------------------------------------------------------------------ Kneser-Ney
class KN:
    """Interpolated Kneser-Ney, orders 1..N, one absolute discount per order
    D_k = n1 / (n1 + 2 n2) on the statistic used at that order (counts at the top order,
    continuation counts below).  The base is uniform over V."""

    def __init__(self, train, N=6):
        self.N = N
        s = "".join(chr(48 + int(x)) for x in train)
        cnt = [None] + [collections.Counter(s[i:i + k] for i in range(len(s) - k + 1)) for k in range(1, N + 1)]
        stat = [None] * (N + 1)
        stat[N] = cnt[N]
        for k in range(1, N):
            c = collections.Counter()
            for g in cnt[k + 1]:
                c[g[1:]] += 1
            stat[k] = c
        self.stat, self.tot, self.typ, self.D = stat, [None] * (N + 1), [None] * (N + 1), [None] * (N + 1)
        for k in range(1, N + 1):
            tot, typ = collections.Counter(), collections.Counter()
            for g, v in stat[k].items():
                tot[g[:-1]] += v
                typ[g[:-1]] += 1
            self.tot[k], self.typ[k] = tot, typ
            vals = collections.Counter(stat[k].values())
            n1, n2 = vals.get(1, 0), vals.get(2, 0)
            self.D[k] = n1 / (n1 + 2 * n2) if n1 + 2 * n2 > 0 else 0.5

    def probs(self, ctx, w):
        """P_k(w | last k-1 of ctx) for k = 1..N (list index k-1)."""
        p = 1.0 / V
        out = []
        for k in range(1, self.N + 1):
            c = ctx[len(ctx) - (k - 1):] if k > 1 else ""
            if k > 1 and len(c) < k - 1:
                out.append(p)
                continue
            t = self.tot[k].get(c, 0)
            if t:
                D = self.D[k]
                p = max(self.stat[k].get(c + w, 0) - D, 0) / t + D * self.typ[k][c] / t * p
            out.append(p)
        return out

    def score(self, test):
        """bits summed per interpolation level 1..N (level N = this model's order-N estimate; the
        lower levels are KN lower-order distributions, not standalone order-k models), and
        P(boundary) at level min(5, N) and N."""
        s = "".join(chr(48 + int(x)) for x in test)
        bits = np.zeros(self.N)
        bnd = chr(48 + BND)
        pb = {k: [] for k in {min(5, self.N), self.N}}
        for i, w in enumerate(s):
            ctx = s[max(0, i - self.N + 1):i]
            pr = self.probs(ctx, w)
            bits -= np.log2(pr)
            pbn = pr if w == bnd else self.probs(ctx, bnd)
            for k in pb:
                pb[k].append(pbn[k - 1])
        return bits, {k: np.array(v) for k, v in pb.items()}


def boundary_stats(pb, test):
    truth = (np.asarray(test) == BND)
    pred = pb > 0.5
    tp = int((pred & truth).sum())
    fp = int((pred & ~truth).sum())
    fn = int((~pred & truth).sum())
    acc = float((pred == truth).mean())
    f1 = 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    return {"acc": acc, "f1": f1, "base": float(truth.mean())}


# ------------------------------------------------------------------ transformer
CTX = 128
D_MODEL, N_LAYER, N_HEAD = 144, 4, 4
BATCH = 16
LR = 1e-3
EMB_STD = 0.02


def _torch():
    import torch
    torch.set_num_threads(int(os.environ.get("T44", "1")))
    return torch


def make_model(seed):
    torch = _torch()
    nn = torch.nn

    class Blk(nn.Module):
        def __init__(s):
            super().__init__()
            s.l1 = nn.LayerNorm(D_MODEL)
            s.a = nn.MultiheadAttention(D_MODEL, N_HEAD, dropout=0.1, batch_first=True)
            s.l2 = nn.LayerNorm(D_MODEL)
            s.f = nn.Sequential(nn.Linear(D_MODEL, 4 * D_MODEL), nn.GELU(),
                                nn.Linear(4 * D_MODEL, D_MODEL), nn.Dropout(0.1))

        def forward(s, x, m):
            h = s.l1(x)
            x = x + s.a(h, h, h, attn_mask=m, need_weights=False, is_causal=True)[0]
            return x + s.f(s.l2(x))

    class LM(nn.Module):
        def __init__(s):
            super().__init__()
            s.emb = nn.Embedding(V, D_MODEL)
            s.pos = nn.Embedding(CTX, D_MODEL)
            s.blocks = nn.ModuleList([Blk() for _ in range(N_LAYER)])
            s.ln = nn.LayerNorm(D_MODEL)
            s.drop = nn.Dropout(0.1)

        def forward(s, x):
            T = x.shape[1]
            m = torch.nn.Transformer.generate_square_subsequent_mask(T)
            h = s.drop(s.emb(x) + s.pos.weight[:T])
            for b in s.blocks:
                h = b(h, m)
            return s.ln(h) @ s.emb.weight.T          # tied embeddings

    torch.manual_seed(seed)
    m = LM()
    with torch.no_grad():
        m.emb.weight.normal_(0, EMB_STD)
        m.pos.weight.normal_(0, EMB_STD)
    return m


def n_params(model):
    return sum(p.numel() for p in model.parameters())


def reinit_embeddings(model, seed):
    """Variant B: fresh symbol embeddings (tied output) for ids 1..63; boundary row 0 kept."""
    torch = _torch()
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        model.emb.weight[1:] = torch.randn(V - 1, D_MODEL, generator=g) * EMB_STD


def _batches(stream, rng):
    n = len(stream) - CTX - 1
    ix = rng.integers(0, n, size=BATCH)
    x = np.stack([stream[i:i + CTX + 1] for i in ix])
    return x


def evaluate(model, stream, want_boundary=False):
    """Total bits over every position of the stream except position 0 (windows of CTX, stride
    CTX/2; each position scored once with >= CTX/2 context except in the first window).
    Windows are run in batches of 32 (same numbers as one at a time)."""
    torch = _torch()
    model.eval()
    s = torch.as_tensor(stream)
    n = len(stream)
    half = CTX // 2
    starts = list(range(0, max(1, n - CTX), half))
    if starts[-1] + CTX < n - 1:
        starts.append(n - 1 - CTX)
    first, done = [], 1                              # first scored offset inside each window
    for st in starts:
        first.append(max(done, st + 1) - (st + 1))
        done = st + CTX + 1
    tot, pbs = 0.0, []
    with torch.no_grad():
        for b in range(0, len(starts), 32):
            sts = starts[b:b + 32]
            X = torch.stack([s[st:st + CTX + 1] for st in sts])
            lp = torch.log_softmax(model(X[:, :-1]), -1)
            g = lp.gather(2, X[:, 1:].unsqueeze(2)).squeeze(2)
            for r, st in enumerate(sts):
                f0 = first[b + r]
                tot -= float(g[r, f0:].sum()) / math.log(2)
                if want_boundary:
                    pbs.append(lp[r, f0:, BND].exp().numpy())
    model.train()
    if want_boundary:
        return tot, np.concatenate(pbs)
    return tot


def train(model, stream, steps, seed, val=None, eval_every=None, warmup=50, lr=LR):
    """AdamW, linear warmup then cosine to 0.  With val: keep the state with the lowest val
    bits (checked every eval_every steps and at the end) and restore it."""
    torch = _torch()
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda t: min(1.0, (t + 1) / warmup) * 0.5 * (1 + math.cos(math.pi * min(t, steps) / steps)))
    best = (float("inf"), None, -1)
    model.train()
    for t in range(steps):
        x = torch.as_tensor(_batches(stream, rng))
        lo = model(x[:, :-1])
        loss = torch.nn.functional.cross_entropy(lo.reshape(-1, V), x[:, 1:].reshape(-1))
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        if val is not None and ((t + 1) % eval_every == 0 or t + 1 == steps):
            vb = evaluate(model, val) / (len(val) - 1)
            if vb < best[0]:
                best = (vb, {k: v.clone() for k, v in model.state_dict().items()}, t + 1)
    if val is not None:
        model.load_state_dict(best[1])
        return {"val_bits": best[0], "best_step": best[2]}
    return {}


# ------------------------------------------------------------------ io
def append_jsonl(path, rec):
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def read_jsonl(path):
    if not pathlib.Path(path).exists():
        return []
    return [json.loads(l) for l in open(path) if l.strip()]
