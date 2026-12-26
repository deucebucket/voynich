import sys, collections, numpy as np
W=sys.argv[1]
sys.path.insert(0, W+"/scripts38")
import common38 as C
v=C.voynich()
cell=lambda t: t["cu"]=="A"
IS_PH=lambda t: t["se"]=="pharmaceutical"
r=C.t1(v, C.unit_count("ckh"), IS_PH, cell, n_perm=2000)
print("T1 currierA", round(r["rate_pharma"],1), round(r["rate_other"],1), round(r["z"],2), r["p"], r["pages"], r["pharma_pages"])
# page order & pharma positions
pages=collections.OrderedDict()
for t in v:
    if cell(t):
        p=pages.setdefault(t["pg"],[collections.Counter(),0,IS_PH(t),t["se"],t.get("hd"),t.get("qu")])
        p[0].update(t["u"]); p[1]+=1
ids=list(pages); ph=np.array([pages[i][2] for i in ids]); n=np.array([pages[i][1] for i in ids],float)
print("pharma idx", np.where(ph)[0].tolist(), "of", len(ids)); print([ids[i] for i in np.where(ph)[0]])
print("keys", sorted(v[0].keys()))
units=collections.Counter(); [units.update(pages[i][0]) for i in ids]
k=int(ph.sum()); rng=np.random.default_rng(1)
def D(c,m): return 1000*(c[m].sum()/n[m].sum()-c[~m].sum()/n[~m].sum())
masks=[]
for _ in range(2000):
    m=np.zeros(len(ids),bool); m[rng.choice(len(ids),k,replace=False)]=True; masks.append(m)
# contiguous block masks (circular) of 16 pages
blocks=[]
for s in range(len(ids)):
    m=np.zeros(len(ids),bool); m[[(s+j)%len(ids) for j in range(k)]]=True; blocks.append(m)
sig=0; tot=0; out=[]
for g,cnt in units.items():
    if 1000*cnt/n.sum()<10: continue
    c=np.array([pages[i][0][g] for i in ids],float)
    o=D(c,ph); nu=np.array([D(c,m) for m in masks])
    p2=(1+(np.abs(nu-nu.mean())>=abs(o-nu.mean())).sum())/2001
    bl=np.array([D(c,m) for m in blocks if not (m&ph).any()])
    pb=(1+(np.abs(bl-bl.mean())>=abs(o-bl.mean())).sum())/(len(bl)+1)
    tot+=1; sig+= p2<0.01; out.append((g,round(o,1),round(p2,4),round(pb,3)))
print("units rate>=10/1000:",tot,"two-sided p<0.01:",sig)
for x in sorted(out,key=lambda x:x[2]): print(x)
# block null on pure non-pharma pages: how often does a contiguous 16-page block differ at page-perm p<0.01 for ckh?
c=np.array([pages[i][0]["ckh"] for i in ids],float)
np_idx=np.where(~ph)[0]; c2=c[np_idx]; n2=n[np_idx]; L2=len(np_idx)
def D2(m): return 1000*(c2[m].sum()/n2[m].sum()-c2[~m].sum()/n2[~m].sum())
nul=[]
for _ in range(2000):
    m=np.zeros(L2,bool); m[rng.choice(L2,k,replace=False)]=True; nul.append(D2(m))
nul=np.array(nul); hi=np.quantile(nul,0.99); lo=np.quantile(nul,0.01)
bd=[]
for s in range(L2-k+1):
    m=np.zeros(L2,bool); m[s:s+k]=True; bd.append(D2(m))
bd=np.array(bd); print("non-pharma A contiguous blocks:",len(bd),"frac exceeding one-sided 0.01 page-perm crit:",(bd>=hi).mean(),"two-sided:",((bd>=hi)|(bd<=lo)).mean(),"max block D",bd.max().round(1),"obs pharma D",round(D(c,ph),1))
