import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, random, sys, re
import numpy as np
B=str(main_root())
sys.path.insert(0,B+"/scripts")
from vstats import bigram_conditional_entropy as H2
C=json.load(open(B+"/data/corpora2.json"))
def segs(toks):
    s=[];cur=[];cid=None
    for i,t in enumerate(toks):
        if t["ln"]!=cid:
            if cur: s.append(cur)
            cur=[];cid=t["ln"]
        cur.append(i)
    s.append(cur); return s
def blockwords(name):
    toks=C[name]["tokens"]; sg=segs(toks)
    if name=="latin": bl=[[i for s in sg[k:k+10] for i in s] for k in range(0,len(sg),10)]
    elif name=="italian":
        bl=[];cur=[]
        for i,t in enumerate(toks):
            if t["pi"] and cur: bl.append(cur);cur=[]
            cur.append(i)
        bl.append(cur)
    else:
        bl=[];cur=[];pg=None
        for i,t in enumerate(toks):
            if t["pg"]!=pg and cur: bl.append(cur);cur=[]
            pg=t["pg"];cur.append(i)
        bl.append(cur)
    return [[toks[i]["w"] for i in b] for b in bl]
def div(blocks,mintok=5):
    counts=collections.Counter(w for b in blocks for w in b)
    lo=collections.Counter();ro=collections.Counter();ls=collections.defaultdict(set);rs=collections.defaultdict(set)
    for b in blocks:
        for a,c in zip(b,b[1:]):
            ro[a]+=1;rs[a].add(c);lo[c]+=1;ls[c].add(a)
    d=[]
    for w,c in counts.items():
        if c<mintok: continue
        d.append(((len(ls[w])/lo[w] if lo[w] else 0)+(len(rs[w])/ro[w] if ro[w] else 0))/2)
    return float(np.median(d)),float(np.mean(d)),len(d),len(counts)
def stats(blocks):
    ws=[w for b in blocks for w in b]
    return "div med %.3f mean %.3f (n>=5 types %d, types %d) meanlen %.2f tokens %d"%(*div(blocks),np.mean([len(w) for w in ws]),len(ws))
def shuf(blocks,rng,glob=False):
    if glob:
        ws=[w for b in blocks for w in b]; rng.shuffle(ws); out=[];k=0
        for b in blocks: out.append(ws[k:k+len(b)]);k+=len(b)
        return out
    o=[]
    for b in blocks:
        b=list(b);rng.shuffle(b);o.append(b)
    return o
V="aeiou"
def onset(w):
    i=0
    while i<len(w) and w[i] not in V: i+=1
    return w[:i],w[i:]
for n in ["voynich","latin","italian"]:
    bl=blockwords(n); rng=random.Random(5)
    print("==",n,"real:",stats(bl))
    sb=[div(shuf(bl,rng))[0] for _ in range(10)]; sg=[div(shuf(bl,rng,True))[0] for _ in range(10)]
    print("   own shuffle within-block median div: %.3f sd %.3f | global shuffle %.3f sd %.3f"%(np.mean(sb),np.std(sb),np.mean(sg),np.std(sg)))
    if n=="voynich": continue
    T={}
    # (1) one-to-many: random choice among k suffixes (homophonic / free-variation ludling)
    rng=random.Random(6)
    T["rand-suffix k=3 (one-to-many)"]=[[w+rng.choice(["a","o","y"]) for w in b] for b in bl]
    # (2) word-splitting ludling: onset+nucleus chunk | rest (each word -> up to 2 tokens)
    def split(w):
        if len(w)<=3: return [w]
        h=len(w)//2; return [w[:h],w[h:]]
    T["split each word in two (boundary-altering)"]=[[p for w in b for p in split(w)] for b in bl]
    # (3) syllable-ish split: break before each consonant that follows a vowel
    def syl(w): return [x for x in re.findall(r"[^aeiou]*[aeiou]+(?:[^aeiou]+$)?|[^aeiou]+$",w) if x] or [w]
    T["syllable split (boundary-altering)"]=[[p for w in b for p in syl(w)] for b in bl]
    # (4) re-spacing: ignore word boundaries, cut letter stream every 4 letters
    def resp(b,k):
        s="".join(b); return [s[i:i+k] for i in range(0,len(s),k)]
    T["respace every 4 letters"]=[resp(b,4) for b in bl]
    # (5) many-to-one: drop vowels after first letter (abjad-like)
    T["drop non-initial vowels (many-to-one)"]=[[w[0]+"".join(c for c in w[1:] if c not in V) for w in b] for b in bl]
    # (6) truncate to 3 letters (many-to-one)
    T["truncate to 3 letters (many-to-one)"]=[[w[:3] for w in b] for b in bl]
    # (7) context-dependent per-word: suffix chosen by position-in-line parity (still 'per word', one-to-many)
    T["pig latin (reference, bijective-ish)"]=[[(w+"ay" if w[0] in V else onset(w)[1]+onset(w)[0]+"ay") for w in b] for b in bl]
    for k,v in T.items(): print("   %-45s %s"%(k,stats(v)))
print("---- one-to-many dose response")
for n in ["latin","italian"]:
    bl=blockwords(n)
    for k in [2,3]:
      for p in [0.5,1.0]:
        r=[]
        for seed in range(5):
            rng=random.Random(seed)
            suf=["a","o","y"][:k]
            r.append(div([[ (w+rng.choice(suf) if rng.random()<p else w+suf[0]) for w in b] for b in bl])[0])
        print(n,"k",k,"p",p,"median div %.3f sd %.3f"%(np.mean(r),np.std(r)))
