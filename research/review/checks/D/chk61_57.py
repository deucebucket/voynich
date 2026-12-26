import sys,importlib.util,numpy as np
from pathlib import Path
W=Path(sys.argv[1])
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); sys.modules[n]=m; s.loader.exec_module(m); return m
m=load('v613',W/'scripts61/613_variants.py')
V=m.voynich(); G=('f','p','k','t')
st=m.Setup(V,'d',G); O,Ot=m.counts_O(st.words,'d',G); print('O',O)
N={x:[] for x in G}
for s in range(40):
    w=st.relabel(np.random.default_rng(m.SEED*1000+s)); o,_=m.counts_O(w,'d',G)
    for x in G: N[x].append(o[x])
E_={x:float(np.mean(N[x])) for x in G}; print('null40',{x:(round(E_[x],1),round(float(np.std(N[x])),1)) for x in G},'delta',round(m.delta(O,E_,G),3))
s57=load('s573',W/'scripts57/573_voynich_strokes.py')
V2=s57.L.load_corpus('voynich_running',version='10b'); C=s57.types_of(V2)
print('57 share',s57.minimal_pair_stats(C,s57.V_SUBS,s57.V_RUNS)['share_types'], 'null', s57.own_null(C,11,1).mean())
# extra: Voynich null when random rule sets drawn only from pairs within same broad class? and Timm-relevant: how much of 0.691 is from e/i runs alone and ch-sh,k-t alone
for name,subs,runs in [('runs only',[],['i','e']),('k-t,ch-sh only',[('k','t'),('ch','sh')],[]),('subs only',s57.V_SUBS,[])]:
    print(name, round(s57.minimal_pair_stats(C,subs,runs)['share_types'],3))
nul=s57.own_null(C,9,2,nsets=30); print('null9 max',nul.max(), 'n>=obs', (nul>=s57.minimal_pair_stats(C,s57.V_SUBS,[])['share_types']).sum())
