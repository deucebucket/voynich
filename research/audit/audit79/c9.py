import random, copy, collections
import r9lib as R
C=R.corpora
def runsplits(toks, blocks, label, which=("PARITY","LINEPAR","QINIT","GALLOWS","HALF")):
    R.TOK=toks
    import builtins
    base=R.metrics(toks,R.full_stream(blocks))
    print(f"-- {label}: BASE H2 {base['H2']:.3f} div {base['neighbor_div_median']} mwl {base['mean_word_len']:.2f}")
    for sn in which:
        row=[]
        for side,keep in R.SPLITS[sn]:
            # lambdas reference module-global TOK in r9lib
            st=R.select(blocks,keep); m=R.metrics(toks,st)
            fracA=sum(1 for _,i in st if toks[i].get("src")=="A")/max(1,len(st)) if "src" in toks[0] else None
            row.append(f"{side} n {m['tokens']} H2 {m['H2']:.3f} div {m['neighbor_div_median']} mwl {m['mean_word_len']:.2f}"+(f" fracA {fracA:.2f}" if fracA is not None else ""))
        print(f"   {sn:8s} "+" | ".join(row))
V=C["voynich"]["tokens"]; vb=R.blocks_by_page(V)
# 1. null for PARITY H2 gap: random per-token assignment, and parity w/o line edges
R.TOK=V
full=R.full_stream(vb)
rng=random.Random(0); gaps=[]
for d in range(40):
    mask={i:rng.random()<0.5395 for _,i in full}
    a=R.metrics(V,[x for x in full if mask[x[1]]])["H2"]; b=R.metrics(V,[x for x in full if not mask[x[1]]])["H2"]
    gaps.append(abs(a-b))
gaps.sort(); print("random-half |dH2| null: median %.4f  max %.4f (40 draws); observed PARITY gap 0.0847, HALF gap 0.0093"%(gaps[20],gaps[-1]))
def sel(keep): return R.select(vb,keep)
for lab,cond in (("parity, drop line-first",lambda pos,L: pos>=1),("parity, drop first+last",lambda pos,L: 1<=pos<L-1),("parity, drop first 2 + last 2",lambda pos,L: 2<=pos<L-2)):
    e=R.metrics(V,sel(lambda b,li,pos,L,ti: cond(pos,L) and pos%2==0)); o=R.metrics(V,sel(lambda b,li,pos,L,ti: cond(pos,L) and pos%2==1))
    print(f"{lab}: even n {e['tokens']} H2 {e['H2']:.3f} mwl {e['mean_word_len']:.2f} | odd n {o['tokens']} H2 {o['H2']:.3f} mwl {o['mean_word_len']:.2f}")
for p in range(4):
    m=R.metrics(V,sel(lambda b,li,pos,L,ti: pos==p)); print(f"  line position {p}: n {m['tokens']} H2 {m['H2']:.3f} mwl {m['mean_word_len']:.2f}")
m=R.metrics(V,sel(lambda b,li,pos,L,ti: pos==L-1 and L>1)); print(f"  line-final: n {m['tokens']} H2 {m['H2']:.3f} mwl {m['mean_word_len']:.2f}")
m=R.metrics(V,sel(lambda b,li,pos,L,ti: 1<=pos<L-1)); print(f"  interior: n {m['tokens']} H2 {m['H2']:.3f} mwl {m['mean_word_len']:.2f}")
# 2. positive controls on Voynich skeleton: stream A = Latin (Bede), stream B = Italian (Dante)
A=C["latin"]["tokens"]; I=C["italian"]["tokens"]
def synth(rule, seed=3):
    rng=random.Random(seed); out=[]; ia=ib=0
    for k,t in enumerate(V):
        useA = rule(k,rng)
        srct = A[ia] if useA else I[ib]
        if useA: ia+=1
        else: ib+=1
        n=dict(t); n["w"]=srct["w"]; n["u"]=srct["u"]; n["src"]="A" if useA else "B"
        out.append(n)
    return out
for lab,rule in (("PC1 running alternation A,B,A,B (ignores line ends)",lambda k,r:k%2==0),
                 ("PC2 random interleave p=0.5",lambda k,r:r.random()<0.5),
                 ("PC3 keyed pattern ABBABAAB repeating",lambda k,r:"ABBABAAB"[k%8]=="A")):
    T=synth(rule); runsplits(T,R.blocks_by_page(T),lab,which=("PARITY","LINEPAR","HALF"))
# per-line alternation (the only one script's PARITY is aligned with)
out=[];ia=ib=0
T=[]
for blk in vb:
    for seg in blk:
        for pos,ti in enumerate(seg):
            useA=pos%2==0; srct=A[ia] if useA else I[ib]
            if useA: ia+=1
            else: ib+=1
            n=dict(V[ti]); n["w"]=srct["w"]; n["u"]=srct["u"]; n["src"]="A" if useA else "B"; T.append((ti,n))
T=[n for _,n in sorted(T,key=lambda x:x[0])]
runsplits(T,R.blocks_by_page(T),"PC0 per-line alternation (restarts each line)",which=("PARITY","LINEPAR","HALF"))
print("pure streams for reference: Latin H2 3.485 mwl 6.07; Italian H2 3.392 mwl 3.86")
