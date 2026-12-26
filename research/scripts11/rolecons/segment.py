"""Documents, paragraph proxies, splits and the coherence diagnostic.

Rules (identical for every treebank; sizes in word tokens, punctuation excluded):
  run        maximal sequence of sentences of one stream whose order keys are consecutive
             (gap <= treebanks.MAX_GAP)
  document   a real document (if the treebank marks one) restricted to one run; otherwise
             a run cut greedily into pieces of >= DOC_TOKENS (short tail joins the piece
             before it)
  paragraph  real '# newpar' paragraphs where the registry says they are usable;
             otherwise, inside each document, consecutive sentences joined greedily until
             the paragraph holds >= PAR_TOKENS (short tail joins the paragraph before it)
"""
import random
from .treebanks import MAX_GAP

DOC_TOKENS = 1000
PAR_TOKENS = 100
MIN_TAIL = 0.5


def _greedy(items, size_of, target):
    out, cur, n = [], [], 0
    for it in items:
        cur.append(it)
        n += size_of(it)
        if n >= target:
            out.append(cur)
            cur, n = [], 0
    if cur:
        if out and n < MIN_TAIL * target:
            out[-1].extend(cur)
        else:
            out.append(cur)
    return out


def build_docs(sents, real_newpar):
    """sents: list of dicts with stream, order, real_doc, newpar, surf.  Returns a list of
    documents; a document is a list of paragraphs; a paragraph is a list of sentences."""
    streams = {}
    for s in sents:
        streams.setdefault(s["stream"], []).append(s)
    docs = []
    for key in streams:
        ss = sorted(streams[key], key=lambda s: s["order"])
        runs, cur = [], [ss[0]]
        for a, b in zip(ss, ss[1:]):
            if b["order"] - a["order"] > MAX_GAP or b["order"] == a["order"]:
                runs.append(cur)
                cur = [b]
            else:
                cur.append(b)
        runs.append(cur)
        for run in runs:
            pieces = [run] if run[0]["real_doc"] else _greedy(run, lambda s: len(s["surf"]), DOC_TOKENS)
            for piece in pieces:
                if real_newpar:
                    pars, cp = [], []
                    for s in piece:
                        if s["newpar"] and cp:
                            pars.append(cp)
                            cp = []
                        cp.append(s)
                    pars.append(cp)
                else:
                    pars = _greedy(piece, lambda s: len(s["surf"]), PAR_TOKENS)
                docs.append(pars)
    return docs


def doc_tokens(doc):
    return sum(len(s["surf"]) for p in doc for s in p)


def split_docs(docs, seed, n_eval, n_dev, min_doc_tokens=PAR_TOKENS):
    """Seeded document-level split: eval, dev (hyperparameters), struct (gold structure
    training).  Whole documents only, so no sentence is shared between splits.  Documents
    shorter than one paragraph go to struct (they cannot test a paragraph effect)."""
    idx = list(range(len(docs)))
    random.Random(seed).shuffle(idx)
    out = {"eval": [], "dev": [], "struct": []}
    te = td = 0
    for i in idx:
        n = doc_tokens(docs[i])
        if n < min_doc_tokens:
            out["struct"].append(i)
        elif te < n_eval:
            out["eval"].append(i)
            te += n
        elif td < n_dev:
            out["dev"].append(i)
            td += n
        else:
            out["struct"].append(i)
    return {k: sorted(v) for k, v in out.items()}


def coherence(docs, seed=0, top_exclude=100, n_pairs=20000):
    """Do adjacent sentences share more vocabulary than random sentence pairs?  Mean
    Jaccard overlap of the non-frequent types (the top_exclude most frequent types are
    dropped) for (a) adjacent sentences in the same paragraph, (b) random sentence pairs.
    A ratio near 1 means the 'paragraphs' are not connected discourse."""
    from collections import Counter
    sents, adj = [], []
    for d in docs:
        for p in d:
            for j, s in enumerate(p):
                sents.append([t[0] for t in s["surf"]])
                if j:
                    adj.append((len(sents) - 2, len(sents) - 1))
    cnt = Counter(w for s in sents for w in s)
    stop = {w for w, _ in cnt.most_common(top_exclude)}
    sets = [set(s) - stop for s in sents]

    def jac(pairs):
        v = [len(sets[a] & sets[b]) / len(sets[a] | sets[b]) for a, b in pairs if sets[a] | sets[b]]
        return sum(v) / max(1, len(v))
    rng = random.Random(seed)
    if len(adj) > n_pairs:
        adj = rng.sample(adj, n_pairs)
    rnd = [(rng.randrange(len(sents)), rng.randrange(len(sents))) for _ in range(len(adj))]
    rnd = [(a, b) for a, b in rnd if a != b]
    ja, jr = jac(adj), jac(rnd)
    return {"adjacent_jaccard": ja, "random_jaccard": jr, "ratio": ja / jr if jr else None, "n_pairs": len(adj)}
