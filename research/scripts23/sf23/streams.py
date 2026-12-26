"""Corpora as unit streams.  A token is a lib10-style dict (w, u, pg, ln, par, brk, plus
se/cu/hd for Voynich and `gold` for treebanks).  A stream is the token list carved into
units (U axis) with every boundary as an integer array; the model only sees `u`."""
import gzip, json, random, sys
import numpy as np
from .paths import BASE, UD
from . import roles

sys.path.insert(0, str(BASE / "scripts10"))
VOY_WORDS = 35070
TREEBANK = {"la": "la_proiel", "it": "it_isdt", "en": "en_ewt"}


def voynich_tokens():
    import lib10
    return lib10.load_corpus("voynich_running", version="10b")


def merge_uncertain(tokens):
    import lib10
    return lib10.merge_uncertain_spaces(tokens, version="10b")


def uncertain_rate(tokens):
    sa = [t.get("sa") for t in tokens]
    return sa.count("uncertain") / max(1, sa.count("uncertain") + sa.count("certain"))


def treebank_sents(lang, split):
    with gzip.open(UD / f"{TREEBANK[lang]}.json.gz", "rt", encoding="utf-8") as f:
        return [s for s in json.load(f)["sents"] if s["split"] == split]


def treebank_tokens(lang, split="eval", max_words=VOY_WORDS):
    """Masked-control tokens: sentence = line, paragraph proxy = par, document = page.
    Whole documents are taken in corpus order until `max_words` is reached."""
    toks, last_doc = [], None
    for si, s in enumerate(treebank_sents(lang, split)):
        if s["doc"] != last_doc and max_words and len(toks) >= max_words:
            break
        last_doc = s["doc"]
        for j, w in enumerate(s["w"]):
            toks.append({"w": w, "u": list(w), "pg": s["doc"], "ln": si, "par": (s["doc"], s["par"]),
                         "brk": False, "gold": roles.gold7(s["upos"][j], s["slot"][j])})
    return toks


def random_joins(tokens, rate, seed=23):
    """U4 for a control: join a word to the next one in its sentence with probability `rate`."""
    rng, out, i = random.Random(seed), [], 0
    while i < len(tokens):
        t = dict(tokens[i])
        while i + 1 < len(tokens) and tokens[i + 1]["ln"] == t["ln"] and rng.random() < rate:
            i += 1
            t["w"] += tokens[i]["w"]
        t["u"] = list(t["w"])
        out.append(t)
        i += 1
    return out


def parts(units, p, s):
    """U3: prefix / root / suffix.  Words of p+s units or fewer stay whole."""
    if len(units) <= p + s:
        return ["w:" + "".join(units)]
    return ["p:" + "".join(units[:p]), "r:" + "".join(units[p:len(units) - s]), "s:" + "".join(units[len(units) - s:])]


def carve(t, U, splitter):
    if U in ("U1", "U4"):
        return [t["w"]]
    if U == "U2":
        return list(t["u"])
    return parts(t["u"], *splitter)


def build(tokens, U, splitter=(1, 1)):
    """Carve tokens into a stream.  `seg` counts lib10 `brk` flags so no sentence bridges one."""
    vocab, u, word, line, par, page, seg, gold = {}, [], [], [], [], [], [], []
    ids = {"ln": {}, "par": {}, "pg": {}}
    nseg = 0
    meta = {"se": [], "cu": [], "hd": []}
    for wi, t in enumerate(tokens):
        nseg += bool(t.get("brk"))
        pk = t.get("par", t["pg"])
        for x in carve(t, U, splitter):
            u.append(vocab.setdefault(x, len(vocab)))
            word.append(wi)
            line.append(ids["ln"].setdefault((t["pg"], t["ln"]), len(ids["ln"])))
            par.append(ids["par"].setdefault((t["pg"], pk), len(ids["par"])))
            page.append(ids["pg"].setdefault(t["pg"], len(ids["pg"])))
            seg.append(nseg)
            gold.append(t.get("gold", -1))
            for m in meta:
                meta[m].append(t.get(m))
    a = lambda x: np.asarray(x, dtype=np.int32)
    return {"u": a(u), "word": a(word), "line": a(line), "par": a(par), "page": a(page), "seg": a(seg),
            "gold": a(gold), "V": len(vocab), "vocab": vocab, "meta": meta, "n_pages": len(ids["pg"])}
