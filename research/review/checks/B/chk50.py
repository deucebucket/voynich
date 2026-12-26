import sys, json, numpy as np
sys.path.insert(0,"./scripts50")
import common50 as C
v=C.View(C.voynich(),"voynich")
real=C.m1_rhyme(v)
nul=[C.m1_rhyme(v,v.line_perm(np.random.default_rng(s))) for s in range(30)]
for g in ("g1","g2","g3"):
    m=np.mean([x[g] for x in nul]); print(g,real[g],m,real[g]/m)
# word-shuffle-within-page null: is line-final ending concentration itself above chance (monorhyme)?
def rate(A):
    last=v.le-1; e=A["end2"][last]; w=A["wid"][last]; pg=v.lpage
    ok=(pg[1:]==pg[:-1])&(e[1:]>=0)&(e[:-1]>=0); hit=ok&(e[1:]==e[:-1])&(w[1:]!=w[:-1]); return hit.sum()/ok.sum()
r0=rate(C.tok_arrays(v)); nn=[rate(C.tok_arrays(v,v.word_perm(np.random.default_rng(100+s)))) for s in range(30)]
print("gap1 final-rhyme vs within-page WORD shuffle:",r0,np.mean(nn),np.std(nn),(r0-np.mean(nn))/np.std(nn))
A0=C.tok_arrays(v); cs,cg=C.m2_cv(v,A0); ns=[C.m2_cv(v,C.tok_arrays(v,v.word_perm(np.random.default_rng(s))))[0] for s in range(30)]
print("r_s",cs/np.mean(ns), "vowels",v.vowels)
d=json.load(open("./results50/measures50.json"))["voynich"]
print(json.dumps(d["M1"])[:400]); print(json.dumps(d["M2"])[:500])
dn=json.load(open("./results50/measures50.json"))["dante_nat"]; print("dante M1", json.dumps(dn["M1"])[:300])
