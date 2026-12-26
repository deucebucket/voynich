import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, random, pathlib, sys, collections
R = main_root()
src = (R/"scripts3/20_streams.py").read_text().split("# ---------------- run ----------------")[0]
ns={"__file__":str(R/"scripts3/20_streams.py")}; exec(src, ns)
corpora=ns["corpora"]; H2=ns["bigram_conditional_entropy"]; one_edit=ns["one_edit"]
for name in ["voynich","italian","latin"]:
    toks=corpora[name]["tokens"]
    W=[t["u"] for t in toks]
    fwd=[g for w in W for g in w]
    grev=[g for w in W for g in reversed(w)]            # GLYPH-REV
    full=fwd[::-1]                                       # true backwards reading of glyph stream
    # shuffle-word-order control: boundary pairs randomized, within-word intact
    rng=random.Random(1); Ws=W[:]; rng.shuffle(Ws); shuf=[g for w in Ws for g in w]
    print(name,"H2 fwd",round(H2(fwd),4),"GLYPH-REV",round(H2(grev),4),"TRUE full reversal",round(H2(full),4),"word-order shuffled",round(H2(shuf),4))
# one-edit: ROW vs COL-DOWN vs several within-page shuffles (same within-block convention)
toks=corpora["voynich"]["tokens"]; blocks=ns["blocks_by_page"](toks)
def oe(stream, T):
    p=[(stream[j][1],stream[j+1][1]) for j in range(len(stream)-1) if stream[j][0]==stream[j+1][0]]
    return round(100*sum(one_edit(T[a]["u"],T[b]["u"]) for a,b in p)/len(p),3)
row=ns["stream_row"](blocks); col=ns["stream_col"](blocks)
print("voynich one-edit ROW",oe(row,toks),"COL-DOWN",oe(col,toks))
res=[]
for s in range(8):
    rng=random.Random(s); st=[]
    for b,blk in enumerate(blocks):
        idx=[i for seg in blk for i in seg]; rng.shuffle(idx); st+=[(b,i) for i in idx]
    res.append(oe(st,toks))
print("within-page shuffles one-edit:",res)
# shuffle that preserves each word's column index (permute words among lines within same column k) -> isolates true vertical adjacency from position-in-line vocabulary effects
res=[]
for s in range(8):
    rng=random.Random(100+s); st=[]
    for b,blk in enumerate(blocks):
        width=max(len(x) for x in blk)
        for k in range(width):
            c=[seg[k] for seg in blk if k<len(seg)]; rng.shuffle(c); st+=[(b,i) for i in c]
    res.append(oe(st,toks))
print("COL-DOWN with rows permuted within each column (kills vertical adjacency, keeps column membership):",res)
# line id sanity
ids=collections.Counter(); 
segs=ns["line_segments"](toks); print("line segments",len(segs),"distinct ln",len(set(t["ln"] for t in toks)), "pages",len(blocks), "mean words/line", round(len(toks)/len(segs),2))
