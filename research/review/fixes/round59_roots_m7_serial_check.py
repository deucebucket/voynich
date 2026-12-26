import sys,json,importlib.util
import numpy as np
from scipy.stats import rankdata
W=sys.argv[1]; sys.path.insert(0,W+"/scripts59")
import common59 as K
spec=importlib.util.spec_from_file_location("m593",W+"/scripts59/593_testA.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
P=K.pages(); n=len(P)
tabA,_=K.count_table("raterA")
C=np.column_stack([tabA[k] for k in K.PARTS])
TM=json.loads((K.RES/"text_measures.json").read_text()); M=np.array(TM["corpora"]["voynich"]["M"])
import pathlib; _b=K.BASE; K.BASE=pathlib.Path(__file__).resolve().parents[2]; area,share,strata=K.covariates(); K.BASE=_b; X,lev=K.design(area,share,strata)
rng=np.random.default_rng(1); perms=m.strata_perms(strata,3000,rng)
r=m.a1(C,M,X,perms); i=K.PARTS.index("roots"); j=K.MEASURES.index([x for x in K.MEASURES if x.startswith("M7")][0])
print("raterA roots-M7 rho",round(r["rho"][i,j],3),"raw",r["p_raw"][i,j],"fw",r["p_fw"][i,j],"thr95",round(r["thr95"],3))
# add bound page order as covariate (rank) + order^2
order=np.arange(n,dtype=float)
X2=np.column_stack([X,rankdata(order),rankdata(order)**2/n])
r2=m.a1(C,M,X2,perms); print("+page-order cov: rho",round(r2["rho"][i,j],3),"raw",r2["p_raw"][i,j],"fw",r2["p_fw"][i,j])
# block permutation null: circular shift of count rows within stratum (keeps serial correlation)
Rc=np.nan_to_num(r["Rc"]); Rm=np.nan_to_num(r["Rm"]); obs=abs(r["rho"][i,j])
groups={}
for k,s in enumerate(strata): groups.setdefault(s,[]).append(k)
mx=[];ge=0;N=3000
for _ in range(N):
    pm=np.arange(n)
    for g in groups.values():
        g=np.array(g); sh=rng.integers(len(g)); pm[g]=np.roll(g,sh)
    rp=np.abs(Rc[pm].T@Rm); mx.append(rp.max()); ge+= rp[i,j]>=obs
mx=np.array(mx); print("circular-shift null: raw p",(ge+1)/(N+1),"fw p",((mx>=obs).sum()+1)/(N+1),"thr95",round(np.quantile(mx,.95),3))
# lag-1 autocorrelation of residuals along page order
for nm,v in (("roots",r["Rc"][:,i]),("M7",r["Rm"][:,j])):
    print(nm,"lag1 autocorr of residual ranks",round(np.corrcoef(v[:-1],v[1:])[0,1],3))
print(P[:6],P[-4:])
