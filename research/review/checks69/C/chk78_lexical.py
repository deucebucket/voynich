#!/usr/bin/env python3
"""Review check (exploratory, not a published number): is the label o-register lexical selection or a
layout spelling rule?  (1) share of label tokens whose word type also occurs in PARA text (whole corpus);
(2) among label o-initial tokens 'oX', how often does 'qoX' occur in PARA while 'oX' does not
(q-drop pairs), against the same count for PARA o-initial tokens.  Read-only."""
import sys, collections
from pathlib import Path
B = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(B / "scripts78"))
import lib78 as L
units = L.load_units()
para = collections.Counter(w for u in units if u["lay"] == "PARA" for w in u["w"])
lab = [w for u in units if u["lay"] == "LABEL" for w in u["w"]]
ring = [w for u in units if u["lay"] == "RING" for w in u["w"]]
def share_in_para(ws): return sum(para[w] > 0 for w in ws) / len(ws)
print("label tokens whose type occurs in PARA: %.3f (n %d)" % (share_in_para(lab), len(lab)))
print("ring tokens whose type occurs in PARA:  %.3f (n %d)" % (share_in_para(ring), len(ring)))
for name, ws in (("LABEL", lab), ("RING", ring)):
    o = [w for w in ws if w.startswith("o")]
    qd = sum(1 for w in o if para["q" + w] > 0 and para[w] == 0)
    both = sum(1 for w in o if para["q" + w] > 0 and para[w] > 0)
    none = sum(1 for w in o if para[w] == 0)
    print(name, "o-initial tokens %d: type absent from PARA %d; of those with qoX in PARA %d; oX and qoX both in PARA %d" % (len(o), none, qd, both))
    # o-rate restricted to types also used in PARA
    sh = [w for w in ws if para[w] > 0]
    print(name, "o-initial rate, all %.3f; on types shared with PARA %.3f (n %d)" % (sum(w.startswith('o') for w in ws) / len(ws), sum(w.startswith('o') for w in sh) / len(sh), len(sh)))
pw = [w for u in units if u["lay"] == "PARA" for w in u["w"]]
print("PARA o-initial rate %.3f" % (sum(w.startswith('o') for w in pw) / len(pw)))
