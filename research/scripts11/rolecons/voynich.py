"""Round-10 corpora (scripts10/lib10.py) in the rolecons array format.

  sent  the LINE (split wherever lib10 sets `brk`, so no unit bridges a removed token)
  par   the paragraph (Voynich `par`; for the controls a paragraph starts at each `pi`)
  doc   the page
No gold slots exist: slot = -1 everywhere.
"""
import sys
import numpy as np
from .paths import BASE

sys.path.insert(0, str(BASE / "scripts10"))


def load(name, seg="pseudo", currier=None):
    import lib10
    toks = lib10.load_corpus(name, seg=seg)
    if currier is not None:
        toks = [t for t in toks if t.get("cu") == currier]
    vocab, w, sent, par, doc = {}, [], [], [], []
    si = pi = di = -1
    last_ln = last_par = last_pg = object()
    for t in toks:
        pkey = t.get("par") if "par" in t else None
        new_pg = t["pg"] != last_pg
        new_par = new_pg or (pkey != last_par if pkey is not None else bool(t["pi"]))
        if new_pg:
            di += 1
        if new_par:
            pi += 1
        if new_par or t["ln"] != last_ln or t.get("brk"):
            si += 1
        last_ln, last_par, last_pg = t["ln"], pkey, t["pg"]
        w.append(vocab.setdefault(t["w"], len(vocab)))
        sent.append(si); par.append(pi); doc.append(di)
    a = lambda x: np.asarray(x, dtype=np.int32)
    n = len(w)
    return {"w": a(w), "slot": np.full(n, -1, np.int32), "upos": np.zeros(n, np.int32), "dep": np.zeros(n, np.int32),
            "sent": a(sent), "par": a(par), "doc": a(doc), "V": len(vocab), "vocab": vocab,
            "page_names": [t["pg"] for t in toks], "currier": [t.get("cu") for t in toks]}
