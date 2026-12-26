"""Positive-control builders (test 3).  Each returns a new token list in the lib10
token format; the input is never modified.

inject_titles    a unique name-like token at paragraph starts (a herbal headword)
decorate_starts  a prefix glyph attached to the first word of paragraphs
plant_labels     synthetic labels of which a fraction q comes from the page's own
                 rare words
"""
import random
from collections import Counter, defaultdict

from .common import par_ids


class NameMaker:
    """Letter-trigram Markov model trained on the corpus's rare types (count <= 3).
    make() returns a new string of 5 to 10 letters that is not in the vocabulary and
    was not returned before.  The strings are name-SHAPED only."""

    def __init__(self, tokens, seed):
        cnt = Counter(t["w"] for t in tokens)
        self.vocab = set(cnt)
        self.rng = random.Random(seed)
        self.tab = defaultdict(list)
        for w, c in sorted(cnt.items()):
            if c <= 3 and len(w) >= 4:
                s = "^^" + w + "$"
                for i in range(len(s) - 2):
                    self.tab[s[i:i + 2]].append(s[i + 2])

    def make(self):
        while True:
            s = "^^"
            while len(s) < 14:
                c = self.rng.choice(self.tab[s[-2:]])
                if c == "$":
                    break
                s += c
            w = s[2:]
            if 5 <= len(w) <= 10 and w not in self.vocab:
                self.vocab.add(w)
                return w


def inject_titles(tokens, rate=1.0, seed=0, mode="insert", echo=0.0):
    """mode="insert": the title becomes a new first token of the paragraph.
    mode="replace": the title replaces the paragraph-first word (token count kept; use
    on the pseudo skeleton).  echo: probability that the title is also placed once in
    the body of its paragraph."""
    rng = random.Random(seed)
    maker = NameMaker(tokens, seed + 1)
    pid = par_ids(tokens)
    members = defaultdict(list)
    for i, p in enumerate(pid):
        members[(tokens[i]["pg"], p)].append(i)
    title_at, echo_at = {}, {}
    for key, idxs in members.items():
        if not tokens[idxs[0]]["pi"] or rng.random() >= rate:
            continue
        name = maker.make()
        title_at[idxs[0]] = name
        body = [i for i in idxs[2:] if not tokens[i]["li"] and not tokens[i]["lf"]]
        if body and rng.random() < echo:
            echo_at[rng.choice(body)] = name
    out = []
    for i, t in enumerate(tokens):
        t = dict(t)
        if i in title_at:
            if mode == "replace":
                t["w"], t["u"] = title_at[i], list(title_at[i])
            else:
                new = dict(t, w=title_at[i], u=list(title_at[i]), lf=False, brk=False)
                out.append(new)
                t["pi"] = t["li"] = False
        elif i in echo_at:
            if mode == "replace":
                t["w"], t["u"] = echo_at[i], list(echo_at[i])
            else:
                out.append(dict(t, w=echo_at[i], u=list(echo_at[i]), brk=False))
        out.append(t)
    return out


def decorate_starts(tokens, glyph="g", rate=1.0, seed=0):
    rng = random.Random(seed)
    out = []
    for t in tokens:
        t = dict(t)
        if t["pi"] and rng.random() < rate:
            t["u"] = [glyph] + list(t["u"])
            t["w"] = glyph + t["w"]
        out.append(t)
    return out


def plant_labels(tokens, q=0.3, k=5, seed=0):
    """Every page gets k label tokens.  With probability q a label is a rare type
    (count <= 3) of the page's own text, otherwise a rare type of a page at least two
    pages away.  Text tokens get lt="paragraph", labels lt="label"."""
    rng = random.Random(seed)
    cnt = Counter(t["w"] for t in tokens)
    pages, rare = [], defaultdict(list)
    for t in tokens:
        if not pages or pages[-1] != t["pg"]:
            pages.append(t["pg"])
        if cnt[t["w"]] <= 3:
            rare[t["pg"]].append(t["w"])
    pos = {p: i for i, p in enumerate(pages)}
    far = {p: [x for x in pages if abs(pos[x] - pos[p]) >= 2 and rare[x]] for p in pages}
    out, cur = [], None
    by_page = defaultdict(list)
    for t in tokens:
        by_page[t["pg"]].append(dict(t, lt="paragraph"))
    for p in pages:
        out.extend(by_page[p])
        for j in range(k):
            own = rare[p] and rng.random() < q
            w = rng.choice(rare[p]) if own else rng.choice(rare[rng.choice(far[p])])
            out.append({"w": w, "u": list(w), "pg": p, "ln": f"{p}:label{j}", "li": True,
                        "lf": True, "pi": False, "brk": True, "cu": None, "hd": None,
                        "se": None, "lt": "label"})
    return out
