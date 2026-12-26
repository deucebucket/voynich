#!/usr/bin/env python3
"""Review check, round 72: is part of the non-conservation a word-length (wrap) effect?
Compares unit-length distributions of line-start (LS) and mid-line (MID) words, full corpus,
for non-P words, and the LS/MID ratio of family mass by stem length. Writes nothing."""
import os, sys, importlib.util, pathlib, collections
os.environ["OMP_NUM_THREADS"] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("c721", WT / "scripts72" / "721_conservation.py")
M = importlib.util.module_from_spec(spec); sys.modules["c721"] = M; spec.loader.exec_module(M)
v = M.voynich_corp()
lines = M.eligible(v)
LS = [v.words[ix[0]] for ix in lines]
MID = [v.words[i] for ix in lines for i in ix[1:-1]]
P = M.PFX_V
def mlen(ws): return sum(len(w) for w in ws) / len(ws)
print("mean units LS %.3f MID %.3f ratio %.3f" % (mlen(LS), mlen(MID), mlen(LS) / mlen(MID)))
nLS = [w for w in LS if not M.is_p(w, P)]; nMID = [w for w in MID if not M.is_p(w, P)]
print("non-P: LS %.3f MID %.3f ratio %.3f" % (mlen(nLS), mlen(nMID), mlen(nLS) / mlen(nMID)))
# family mass by stem length: stem = word minus prefix if P-initial
def stem(w): return w[1:] if M.is_p(w, P) else w
cl = collections.Counter(len(stem(w)) for w in LS); cm = collections.Counter(len(stem(w)) for w in MID)
for L_ in range(1, 9):
    print("stem len", L_, "LS share %.3f MID share %.3f ratio %.2f" % (cl[L_] / len(LS), cm[L_] / len(MID), (cl[L_] / len(LS)) / max(cm[L_] / len(MID), 1e-9)))
