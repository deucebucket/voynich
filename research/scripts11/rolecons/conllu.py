"""Minimal CoNLL-U reader.

Yields sentences as dicts:
  comments  {key: value} from '# key = value' lines; bare '# newdoc' / '# newpar' -> ""
  surf      surface tokens, PUNCT removed: list of (form_lower, upos, feats, deprel)
            A multiword token (id range a-b) is ONE surface token (what a reader of the
            written text sees).  Its label comes from its first content-class component
            (VERB/AUX/NOUN/PROPN/ADJ/ADV/NUM); if it has none, from its first component.
  words     syntactic words (id, upos, head, deprel) incl. PUNCT, for gold word-order stats
  misc0     MISC field of the first word line
"""
from .slots import CONTENT_UPOS


def _finish(comments, rows, ranges):
    if not rows:
        return None
    by_id = {r[0]: r for r in rows}
    covered = {}
    for a, b, form in ranges:
        for i in range(a, b + 1):
            covered[i] = (a, b, form)
    surf, done = [], set()
    for r in rows:
        i, form, upos, feats, head, dep, misc = r
        if i in covered:
            a, b, sform = covered[i]
            if a in done:
                continue
            done.add(a)
            comps = [by_id[j] for j in range(a, b + 1) if j in by_id]
            pick = next((c for c in comps if c[2] in CONTENT_UPOS), comps[0])
            if all(c[2] == "PUNCT" for c in comps):
                continue
            surf.append((sform.lower(), pick[2], pick[3], pick[5]))
        elif upos != "PUNCT":
            surf.append((form.lower(), upos, feats, dep))
    return {"comments": comments, "surf": surf,
            "words": [(r[0], r[2], r[4], r[5]) for r in rows], "misc0": rows[0][6]}


def read(path):
    comments, rows, ranges = {}, [], []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                s = _finish(comments, rows, ranges)
                if s:
                    yield s
                comments, rows, ranges = {}, [], []
                continue
            if line.startswith("#"):
                body = line[1:].strip()
                if "=" in body:
                    k, v = body.split("=", 1)
                    comments[k.strip()] = v.strip()
                else:
                    comments[body.split()[0] if body else ""] = ""
                continue
            c = line.split("\t")
            if len(c) < 10:
                continue
            tid = c[0]
            if "." in tid:
                continue
            if "-" in tid:
                a, b = tid.split("-")
                ranges.append((int(a), int(b), c[1]))
                continue
            head = int(c[6]) if c[6].isdigit() else -1
            rows.append((int(tid), c[1], c[3], c[5], head, c[7].split(":")[0], c[9]))
    s = _finish(comments, rows, ranges)
    if s:
        yield s
