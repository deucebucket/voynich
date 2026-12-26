import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, random, sys, math
import numpy as np
B=str(main_root())
sys.path.insert(0,B+"/scripts4"); sys.path.insert(0,B+"/scripts")
from common4 import line_units, signature
C=json.load(open(B+"/data/corpora2.json"))
def L(name):
    toks=C[name]["tokens"]; s=line_units(toks)
    return [[toks[i]["w"] for i in x] for x in s],[[len(toks[i]["u"]) for i in x] for x in s],[toks[x[0]]["pg"] for x in s]
D={n:L(n) for n in ["voynich","italian","latin","generated","shuffled"]}
# Dante minus heading lines
it=[l for l in D["italian"][0] if "canto" not in l]
def minpairs(uw):
    g=collections.defaultdict(set)
    for w in uw:
        if len(w)<3: continue
        for p in range(len(w)): g[(p,tuple(w[:p])+(None,)+tuple(w[p+1:]))].add(w[p])
    return sum(1 for v in g.values() if len(v)>1)
print("Dante w/o 'canto' lines: slot groups", minpairs(it), "of", len(it))
# ---- local frame test: (left, _, right) within line
def local(lines):
    fr=collections.defaultdict(collections.Counter)
    for l in lines:
        for i in range(1,len(l)-1): fr[(l[i-1],l[i+1])][l[i]]+=1
    rep=[f for f,c in fr.items() if sum(c.values())>=2]
    multi=[f for f in rep if len(fr[f])>=2]
    ntri=sum(sum(c.values()) for c in fr.values())
    cov=sum(sum(fr[f].values()) for f in rep)/ntri
    return len(rep),len(multi),round(cov,4),ntri
def shuf_in_page(lines,pgs,rng):
    # shuffle words within page keeping skeleton
    by=collections.defaultdict(list)
    for li,(l,p) in enumerate(zip(lines,pgs)):
        for j in range(len(l)): by[p].append((li,j))
    out=[list(l) for l in lines]
    for p,pos in by.items():
        ws=[lines[a][b] for a,b in pos]; rng.shuffle(ws)
        for (a,b),w in zip(pos,ws): out[a][b]=w
    return out
def shuf_in_line(lines,rng):
    o=[]
    for l in lines:
        l=list(l); rng.shuffle(l); o.append(l)
    return o
print("LOCAL FRAME (A _ B): repeated frames, frames with >=2 fillers, trigram coverage by repeated frames")
for n in ["voynich","italian","latin","generated"]:
    lw,ll,pg=D[n]
    if n in("italian","latin"): pg=[i//30 for i in range(len(lw))] if n=="italian" else [i//10 for i in range(len(lw))]
    real=local(lw)
    rng=random.Random(1)
    sp=[local(shuf_in_page(lw,pg,rng)) for _ in range(20)]
    sl=[local(shuf_in_line(lw,rng)) for _ in range(20)]
    f=lambda xs,k:(round(np.mean([x[k] for x in xs]),1),round(np.std([x[k] for x in xs]),1))
    print(n,"real",real,"| block-shuffle rep",f(sp,0),"multi",f(sp,1),"cov",f(sp,2),"| line-shuffle rep",f(sl,0),"multi",f(sl,1))
# ---- 7e autocorr with nulls
def ac(ll,lag):
    xs=[];ys=[]
    for l in ll:
        for i in range(len(l)-lag): xs.append(l[i]);ys.append(l[i+lag])
    return np.corrcoef(xs,ys)[0,1]
print("AUTOCORR")
for n in ["voynich","italian","latin"]:
    lw,ll,pg=D[n]
    if n=="italian": pg=[i//30 for i in range(len(lw))]
    if n=="latin": pg=[i//10 for i in range(len(lw))]
    rng=random.Random(2)
    real=[ac(ll,k) for k in (1,2,3)]
    sp=np.array([[ac(shuf_in_page(ll,pg,rng),k) for k in (1,2,3)] for _ in range(30)])
    sl=np.array([[ac(shuf_in_line(ll,rng),k) for k in (1,2,3)] for _ in range(30)])
    print(n,"real",np.round(real,3),"block-shuf mean",np.round(sp.mean(0),3),"sd",np.round(sp.std(0),4),"line-shuf mean",np.round(sl.mean(0),3),"sd",np.round(sl.std(0),4))
# voynich excluding line-first and line-last words
lw,ll,pg=D["voynich"]
inner=[l[1:-1] for l in ll if len(l)>=5]
rng=random.Random(3)
print("voynich inner-only real",[round(ac(inner,k),3) for k in (1,2,3)],"line-shuf",np.round(np.mean([[ac(shuf_in_line(inner,rng),k) for k in (1,2,3)] for _ in range(30)],0),3))
