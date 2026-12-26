import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, random, pathlib, collections
import numpy as np
R = main_root()
src = (R/"scripts/03b_solver.py").read_text().split("OPT = slice")[0]
g = {"__file__": str(R/"scripts/03b_solver.py")}; exec(src, g)
quad_table, qscore, solve, freq_order = g["quad_table"], g["qscore"], g["solve_bijective"], g["freq_order"]
bede, dante, voy = g["bede"], g["dante"], g["voy_stream"]
OPT, EVAL = slice(0,9000), slice(30000,39000)
def run(tag, words, split_letters=166388):
    alpha = sorted(set(c for w in words for c in w)); A=len(alpha)
    # split by words: control = first chunk, LM = the rest (disjoint)
    n=0; k=0
    while n < split_letters: n+=len(words[k]); k+=1
    ctrl=[c for w in words[:k] for c in w]; rest=words[k:]
    tab, idx = quad_table([rest], alpha); fo = freq_order([rest], idx)
    print(tag, "alphabet", A, "LM letters", sum(map(len,rest)), "control letters", len(ctrl))
    s=np.array([idx[c] for c in ctrl][EVAL]); print(tag, "TRUE-KEY unseen-text heldout score:", round(qscore(s,np.arange(A),tab,A)/9000,3))
    perm=alpha[:]; random.Random(77).shuffle(perm); enc={c:i for i,c in enumerate(perm)}
    ta=np.zeros(A,dtype=np.int64)
    for c,i in enc.items(): ta[i]=idx[c]
    ids=[enc[c] for c in ctrl]
    for seed in (1,2,3,4):
        ev,a,opt=solve(ids,alpha,tab,OPT,EVAL,fo,seed=seed); print(tag,"control seed",seed,"recov",int((a==ta).sum()),"/",A,"heldout",round(ev/9000,3),flush=True)
    freq=collections.Counter(voy); top=[x for x,_ in freq.most_common(A)]; gid={x:i for i,x in enumerate(top)}
    vids=[gid[x] for x in voy if x in gid]
    for seed in (1,2,3):
        ev,a,opt=solve(vids,alpha,tab,OPT,EVAL,fo,seed=seed); print(tag,"VOYNICH seed",seed,"heldout",round(ev/9000,3),flush=True)
    sh=vids[:]; random.Random(5).shuffle(sh)
    for seed in (1,2):
        ev,a,opt=solve(sh,alpha,tab,OPT,EVAL,fo,seed=seed); print(tag,"glyph-shuffled Voynich (no structure) seed",seed,"heldout",round(ev/9000,3),flush=True)
    return tab, idx, alpha, fo
tabL, idxL, alphaL, foL = run("LATIN(Bede-only, disjoint)", bede)
run("ITALIAN(Dante, disjoint)", dante)
# cross-language: Dante encrypted, solved under honest Latin LM
dl=[c for w in dante for c in w if c in idxL][:166388]; A=len(alphaL)
perm=alphaL[:]; random.Random(78).shuffle(perm); enc={c:i for i,c in enumerate(perm)}
ids=[enc[c] for c in dl]
for seed in (1,2):
    ev,a,opt=solve(ids,alphaL,tabL,OPT,EVAL,foL,seed=seed); print("Dante-cipher under honest Latin LM seed",seed,"heldout",round(ev/9000,3),flush=True)
