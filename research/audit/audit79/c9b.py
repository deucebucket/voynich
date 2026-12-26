import collections
import r9lib as R
V=R.corpora["voynich"]["tokens"]; vb=R.blocks_by_page(V); R.TOK=V
print(collections.Counter(t["cu"] for t in V))
for cu in ("A","B"):
    m=R.metrics(V,R.select(vb,lambda b,li,pos,L,ti: V[ti]["cu"]==cu)); print(cu,m)
ret={"f1r","f3v","f26v","f57v","f67r2","f71r","f72v1","f72v3","f73r"}
print("retouched pages present:", sorted(ret & {t["pg"] for t in V}))
m=R.metrics(V,R.select(vb,lambda b,li,pos,L,ti: V[ti]["pg"] in ret)); print("retouched",m)
S=R.corpora["shuffled"]["tokens"]; sb=R.blocks_by_page(S)
for p in (0,1):
    m=R.metrics(S,R.select(sb,lambda b,li,pos,L,ti: pos==p)); print("shuffled line pos",p,m["H2"],m["mean_word_len"])
