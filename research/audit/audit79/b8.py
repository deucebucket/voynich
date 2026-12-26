import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, sys, random
sys.path.insert(0,str(code_root() / "scripts"))
from vstats import bigram_conditional_entropy as H2f, near_duplicate_rate
import strip71 as s
B=str(main_root())
C=s.corpora
# --- 1. BPE merges: Voynich vs controls
def bpe(words, k):
    words=[list(w) for w in words]
    out={}
    for step in range(1,k+1):
        pc=collections.Counter()
        for w in words:
            for a,b in zip(w,w[1:]): pc[(a,b)]+=1
        (a,b),n=pc.most_common(1)[0]
        m=a+b
        for w in words:
            i=0
            while i<len(w)-1:
                if w[i]==a and w[i+1]==b: w[i:i+2]=[m]
                i+=1
        if step in (5,10,20,30,40,60):
            g=[x for w in words for x in w]
            out[step]=(round(H2f(g),3), len(set(g)), round(len(g)/len(words),2), round(100*near_duplicate_rate([tuple(w) for w in words]),2))
    return out
for name in ["voynich","latin","italian"]:
    raw=[tuple(t["w"]) for t in C[name]["tokens"]]
    g=[x for w in raw for x in w]
    print(name,"letters H2",round(H2f(g),3), "S0 H2", round(H2f([x for t in C[name]["tokens"] for x in t["u"]]),3))
    print("   BPE k:(H2, inventory, mean len, one-edit%)", bpe(raw,60))
# --- 2. frame x suffix (suffix-only strip) vs report's core x suffix
grid=json.load(open(B+"/results8/grid.json"))
def med(x):
    x=sorted(x); m=len(x)//2
    return x[m] if len(x)%2 else (x[m-1]+x[m])/2
for name in ["voynich","latin","italian"]:
    words=[tuple(t["u"]) for t in C[name]["tokens"]]
    inv=grid[name]["inventory"]
    # reconstruct tuple suffixes by matching against word endings
    sufs=set(); pres=set()
    for w in set(words):
        for L in (2,3):
            if len(w)>L:
                if "".join(w[-L:]) in inv["suffixes"]: sufs.add(w[-L:])
                if "".join(w[:L]) in inv["prefixes"]: pres.add(w[:L])
    per=collections.defaultdict(collections.Counter); per2=collections.defaultdict(collections.Counter)
    for w in words:
        c,p,sf=s.strip_word(w,[],list(sufs))
        if sf: per["".join(c)][sf]+=1
        c,p,sf=s.strip_word(w,list(pres),list(sufs))
        if sf: per2["".join(c)][sf]+=1
    for lab,pp in (("report core x suffix",per2),("frame(word minus suffix) x suffix",per)):
        fr=[len(v) for v in pp.values() if sum(v.values())>=10]
        ntok=sum(sum(v.values()) for v in pp.values())
        # length-matched: frames of >=3 units only
        fr3=[len(v) for k,v in pp.items() if sum(v.values())>=10 and len(k)>=3]
        print(f"{name:8s} {lab:36s} tokens {ntok} freq cores {len(fr)} median k {med(fr)} mean {sum(fr)/len(fr):.2f} | cores with >=3 chars: n {len(fr3)} median {med(fr3) if fr3 else None}")
# che family
V=[t["w"] for t in C["voynich"]["tokens"]]
cnt=collections.Counter(V)
print("chein-initial types:", [(w,c) for w,c in cnt.items() if w.startswith("chein")], "chedy",cnt["chedy"])
vw={t["w"]:tuple(t["u"]) for t in C["voynich"]["tokens"]}
inv=grid["voynich"]["inventory"]; print("voynich prefixes",inv["prefixes"])
