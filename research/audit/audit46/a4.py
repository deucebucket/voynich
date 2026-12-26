import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, random, sys, math
B=str(main_root())
sys.path.insert(0,B+"/scripts4"); sys.path.insert(0,B+"/scripts")
from common4 import line_units, signature
C=json.load(open(B+"/data/corpora2.json"))
def lines(name, toks=None):
    toks=toks or C[name]["tokens"]
    return [[toks[i]["w"] for i in s] for s in line_units(toks)], [[toks[i]["u"] for i in s] for s in line_units(toks)]
def minpairs(uw):
    g=collections.defaultdict(list)
    for ui,w in enumerate(uw):
        for p in range(len(w)): g[(p,tuple(w[:p])+(None,)+tuple(w[p+1:]))].append(ui)
    n=0; ex=[]
    for (p,m),mem in g.items():
        bw=collections.Counter(uw[x][p] for x in mem)
        if len(bw)<2: continue
        t=len(mem); n+=t*(t-1)//2-sum(c*(c-1)//2 for c in bw.values()); ex.append((m,sorted(bw)))
    return n,ex
for n in ["voynich","italian","latin","generated","shuffled"]:
    lw,_=lines(n)
    l3=[l for l in lw if len(l)>=3]
    cnt=collections.Counter(len(l) for l in l3)
    same=sum(c*(c-1)//2 for c in cnt.values())
    np_,ex=minpairs(l3)
    print(n,"lines",len(lw),"ge3",len(l3),"same-len pairs",same,"minpairs",np_, "meanlen",sum(map(len,lw))/len(lw))
    for m,ws in ex[:12]: print("    ",m,ws)
    # exact duplicate lines >=3
    d=collections.Counter(tuple(l) for l in l3); print("   dup lines(ge3):",sum(1 for v in d.values() if v>1), [ (k,v) for k,v in d.most_common(3)])
