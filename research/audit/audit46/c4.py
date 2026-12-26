import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, random, sys
import numpy as np
B=str(main_root())
sys.path.insert(0,B+"/scripts4"); sys.path.insert(0,B+"/scripts")
from common4 import line_units
C=json.load(open(B+"/data/corpora2.json"))
def L(name):
    toks=C[name]["tokens"]; s=line_units(toks)
    return [tuple(len(toks[i]["u"]) for i in x) for x in s]
S={n:L(n) for n in ["voynich","italian","latin","generated"]}
def null(name,n,rng):
    counts=[len(l) for l in S[name]]; lengths=[x for l in S[name] for x in l]
    return [tuple(rng.choice(lengths) for _ in range(rng.choice(counts))) for _ in range(n)]
def ov(a,b):
    bs=set(b); ca=collections.Counter(a); cb=collections.Counter(b)
    return sum(1 for s in a if s in bs)/len(a), sum(1 for s in set(a)&bs if ca[s]>=3 and cb[s]>=3)
for o in ["latin","italian","generated"]:
    real=ov(S["voynich"],S[o])
    for mode in ["10000 each (as published)","matched sizes"]:
        fr=[];sh=[]
        for seed in range(30):
            rng=random.Random(seed)
            nv=10000 if mode.startswith("1") else len(S["voynich"]); no=10000 if mode.startswith("1") else len(S[o])
            f,s=ov(null("voynich",nv,rng),null(o,no,rng)); fr.append(f); sh.append(s)
        print(o,"real",round(real[0],4),real[1],"|",mode,"null frac %.4f sd %.4f  shared>=3 %.1f sd %.1f"%(np.mean(fr),np.std(fr),np.mean(sh),np.std(sh)))
# what are overlapping lines? word counts
for o in ["latin","italian"]:
    bs=set(S[o]); c=collections.Counter(len(s) for s in S["voynich"] if s in bs)
    print(o,"overlap by word count",sorted(c.items()))
print("voynich 1-word lines",sum(1 for s in S["voynich"] if len(s)==1),"2-word",sum(1 for s in S["voynich"] if len(s)==2))
# restricted to >=3 words
for o in ["latin","italian"]:
    a=[s for s in S["voynich"] if len(s)>=3]; print(o,"real overlap lines>=3:",ov(a,S[o]))
