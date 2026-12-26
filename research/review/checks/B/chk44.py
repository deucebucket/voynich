import sys, json, importlib.util, pathlib
W=pathlib.Path(sys.argv[1])
sys.path.insert(0,str(W/"scripts44"))
import lm44 as M
C=json.load(open("./results44/cache/corpora44.json"))
for name in ["voynich","noise","latin_bede"]:
    w=C[name]
    tr,va,te=M.fold_split(w,0)
    out=[]
    for k in (1,2,4,5,6):
        kn=M.KN(tr,k); b,pb=kn.score(te); out.append(round(float(b[k-1]),2))
        if k==5: bs=M.boundary_stats(pb[5],te)
    print(name,len(te),out,[round(x/len(te),4) for x in out],bs)
rec=[json.loads(l) for l in open(W/"results44/ngram_real.jsonl")]
for r in rec:
    if r["fold"]==0 and r["corpus"] in("voynich","noise","latin_bede"): print("REP",r["corpus"],[round(x,2) for x in r["bits"]],r["bnd5"])
# boundary: trivial predictor from last glyph only = KN-2
for name in ["voynich","latin_bede","italian_dante","quechua","chinese_pinyin"]:
    w=C[name]; tr,va,te=M.fold_split(w,0); kn=M.KN(tr,2); b,pb=kn.score(te); print("KN2 bnd",name,M.boundary_stats(pb[2],te), "mean wlen", sum(map(len,w))/len(w))
