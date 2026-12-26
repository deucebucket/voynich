import os, sys, json, time, collections
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
B=sys.argv[1]; sys.path.insert(0,B+"/scripts53")
import numpy as np
import common53 as K
t0=time.time()
voy=K.K.voynich(); L=K.L
st=json.load(open(B+"/results53/scores.json"))["voynich"]
mi=K._mi
def zperm(a,b,pages,n_perm=200,seed=1):
    a=np.array([hash(x) for x in a]); b=np.array([hash(x) for x in b])
    g=collections.defaultdict(list)
    for k,p in enumerate(pages): g[p].append(k)
    g=[np.array(v) for v in g.values()]
    obs=mi(a,b); rng=np.random.default_rng(seed); nul=[]; b2=b.copy()
    for _ in range(n_perm):
        for q in g: b2[q]=b[q[rng.permutation(len(q))]]
        nul.append(mi(a,b2))
    return (obs-np.mean(nul))/np.std(nul,ddof=1)
for half in ("eval","full"):
    t=K.subset(voy,half)
    zb,_=K.y_break(t); zw,_=K.y_within(t,n_perm=30)
    ps=K.y_linestart(t); a1=K.y_alt(t,1,n_perm=100); a2=K.y_alt(t,2,n_perm=100)
    print(half,"Y1 %.2f Y2 %.1f Y3 %.3f Y4 %.2f Y5 %.3f Y6 %.3f Y7 %.3f"%(zb,zw,ps[0],ps[1],ps[2],a1,a2), " stored:", {k:round(st[half][k],3) for k in K.YMETRICS} if half in st else "(full: Y1 -0.07 Y2 181 Y3 .208 Y6 .52 Y7 1.16)", flush=True)
    br=K.K.breaks(t); n=len(br)
    # equal-n interior junction control: per page, sample as many within-line adjacent pairs as the page has breaks
    brpg=collections.Counter(t[a]["pg"] for a,_ in br)
    lines=L.groups(t,"ln")
    inner=collections.defaultdict(list)   # all within-line adjacent pairs
    lastpair=collections.defaultdict(list) # pair (second-to-last -> last)  and  firstpair (first->second)
    firstpair=collections.defaultdict(list)
    for idx in lines:
        if len(idx)<3: continue
        pg=t[idx[0]]["pg"]
        for x,y in zip(idx[:-1],idx[1:]): inner[pg].append((x,y))
        lastpair[pg].append((idx[-2],idx[-1])); firstpair[pg].append((idx[0],idx[1]))
    rng=np.random.default_rng(7)
    def sample(pool):
        out=[]
        for pg,k in brpg.items():
            c=pool.get(pg,[])
            if not c: continue
            sel=rng.choice(len(c),min(k,len(c)),replace=False)
            out+=[c[i] for i in sel]
        return out
    def zs(pairs,fa=lambda u:u[-1],fb=lambda u:u[0],seed=1):
        return zperm([fa(t[a]["u"]) for a,b in pairs],[fb(t[b]["u"]) for a,b in pairs],[t[a]["pg"] for a,b in pairs],seed=seed)
    zi=[zs(sample(inner),seed=s) for s in range(10)]
    zl=[zs(sample(lastpair),seed=s) for s in range(5)]
    zf=[zs(sample(firstpair),seed=s) for s in range(5)]
    print("  n breaks",n,"| break z (last unit -> first unit, my perm) %.2f"%zs(br))
    print("  equal-n interior junction z: mean %.1f sd %.1f | penultimate->last pair %.1f | first->second pair %.1f"%(np.mean(zi),np.std(zi),np.mean(zl),np.mean(zf)))
    # edge-overwrite check: features not touched by the line-edge rules
    feats={"first(prev)->last(next)":(lambda u:u[0],lambda u:u[-1]),
           "penult(prev)->second(next)":(lambda u:u[-2] if len(u)>1 else "_",lambda u:u[1] if len(u)>1 else "_"),
           "len(prev)->len(next)":(lambda u:str(min(len(u),8)),lambda u:str(min(len(u),8))),
           "first(prev)->first(next)":(lambda u:u[0],lambda u:u[0]),
           "last(prev)->last(next)":(lambda u:u[-1],lambda u:u[-1])}
    for nm,(fa,fb) in feats.items():
        zbk=zs(br,fa,fb)
        zin=np.mean([zs(sample(inner),fa,fb,seed=s) for s in range(6)])
        print("   %-28s break z %6.2f | interior equal-n z %6.2f"%(nm,zbk,zin))
    print("  sec",round(time.time()-t0),flush=True)
