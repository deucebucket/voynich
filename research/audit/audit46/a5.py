import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, collections, random, sys
import numpy as np
B=str(main_root())
sys.path.insert(0,B+"/scripts")
from vstats import bigram_conditional_entropy as H2
C=json.load(open(B+"/data/corpora2.json"))
def blocks(name):
    toks=C[name]["tokens"]
    segs=[];cur=[];cid=None
    for i,t in enumerate(toks):
        if t["ln"]!=cid:
            if cur: segs.append(cur)
            cur=[];cid=t["ln"]
        cur.append(i)
    segs.append(cur)
    if name=="latin": return toks,[segs[i:i+10] for i in range(0,len(segs),10)]
    bl=[];cur=[];k=None
    key=(lambda s:toks[s[0]]["pg"]) if name!="italian" else None
    if name=="italian":
        p=-1;po=[]
        for t in toks:
            if t["pi"]: p+=1
            po.append(p)
        key=lambda s:po[s[0]]
    for s in segs:
        if key(s)!=k:
            if cur: bl.append(cur)
            cur=[];k=key(s)
        cur.append(s)
    bl.append(cur); return toks,bl
def lines_glyphs(name):
    toks,bl=blocks(name)
    return [[[list(toks[i]["u"]) for i in seg] for seg in b] for b in bl]
def flat(bl): return [g for b in bl for l in b for w in l for g in w]
def flip(bl,phase):  # full boustro: reverse word order and glyph order on alternate lines
    return [[([w[::-1] for w in l[::-1]] if (pos%2==1)==(phase=="A") else l) for pos,l in enumerate(b)] for b in bl]
def flipall(bl): return [[[w[::-1] for w in l[::-1]] for l in b] for b in bl]
def randflip(bl,rng): return [[([w[::-1] for w in l[::-1]] if rng.random()<.5 else l) for l in b] for b in bl]
for n in ["voynich","italian","latin","generated","shuffled"]:
    bl=lines_glyphs(n)
    g=flat(bl)
    print(n,"ROW %.4f | whole-stream reversed %.4f | every line fully reversed %.4f | FULL-A %.4f"%(H2(g),H2(g[::-1]),H2(flat(flipall(bl))),H2(flat(flip(bl,"A")))))
    # positive control: encode as boustrophedon (phase A), then decode attempts
    enc=flip(bl,"A")
    rng=random.Random(0)
    print("   POSITIVE CONTROL: encoded H2 %.4f -> unflip correct phase %.4f (d %.3f), wrong phase %.4f (d %.3f)"%(H2(flat(enc)),H2(flat(flip(enc,"A"))),H2(flat(flip(enc,"A")))-H2(flat(enc)),H2(flat(flip(enc,"B"))),H2(flat(flip(enc,"B")))-H2(flat(enc))))
    # phase-scrambled encode (random half of lines flipped), then per-block-parity decode
    enc2=randflip(bl,rng)
    print("   phase-scrambled encode H2 %.4f -> FULL-A %.4f FULL-B %.4f"%(H2(flat(enc2)),H2(flat(flip(enc2,"A"))),H2(flat(flip(enc2,"B")))))
toks,bl=blocks("voynich")
nl=[len(b) for b in bl]; one=sum(1 for b in bl for l in b if len(l)==1)
print("voynich blocks",len(bl),"lines",sum(nl),"1-word lines",one)
# paragraphs per page and pages where a paragraph starts mid-page
pp=[sum(1 for l in b if toks[l[0]]["pi"]) for b in bl]
print("pages with >1 paragraph start:",sum(1 for x in pp if x>1),"of",len(bl))
# line id examples
print([toks[l[0]]["ln"] for l in bl[0]][:12]); print(sorted(set(t["se"] for t in toks), key=str))
