import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, random, pathlib, collections, numpy as np
R = main_root()
src = (R/"scripts2/11_behavioral.py").read_text()
defs = src.split("# ---------------- run all corpora ----------------")[0].replace('OUT.mkdir(exist_ok=True)','')
ns = {"__file__": str(R/"scripts2/11_behavioral.py")}
exec(defs, ns)
build_bank, zmat, kmeans, adjusted_rand, corpora = ns["build_bank"], ns["zmat"], ns["kmeans"], ns["adjusted_rand"], ns["corpora"]
FEATURES = ns["FEATURES"]
def nd_median(toks, br):
    b = build_bank(toks, br)
    nd = np.array([(v["left_div"]+v["right_div"])/2 for v in b.values()])
    return round(float(np.median(nd)),4), round(float(nd.mean()),4), len(b)
def shuffle_within(toks, groups, seed):
    rng = random.Random(seed); out = [dict(t) for t in toks]
    for idxs in groups:
        pairs = [(out[i]["w"], out[i]["u"]) for i in idxs]; rng.shuffle(pairs)
        for i,(w,u) in zip(idxs,pairs): out[i]["w"], out[i]["u"] = w,u
    return out
def groups_for(name):
    toks = corpora[name]["tokens"]
    if corpora[name]["page_breaks"]:
        g = collections.defaultdict(list)
        for i,t in enumerate(toks): g[t["pg"]].append(i)
        return list(g.values())
    return [list(range(i, min(i+171, len(toks)))) for i in range(0, len(toks), 171)]  # pseudo-pages of Voynich mean page size
print("== neighbor diversity (median, mean, ntypes): real vs own within-page shuffle x5 ==")
for name in ["voynich","latin","italian","generated"]:
    toks, br = corpora[name]["tokens"], corpora[name]["page_breaks"]
    real = nd_median(toks, br)
    sh = [nd_median(shuffle_within(toks, groups_for(name), s), br) for s in range(5)]
    print(name, "real", real, "shuf medians", [x[0] for x in sh], "shuf means", [x[1] for x in sh], flush=True)
# token-level word-bigram repeat: fraction of bigram tokens whose bigram type occurs >=2 times
def big_rep(toks, br):
    brs=set(br); c=collections.Counter((toks[i-1]["w"],toks[i]["w"]) for i in range(1,len(toks)) if i not in brs)
    n=sum(c.values()); return round(sum(v for v in c.values() if v>1)/n,4)
print("== repeated word-bigram token share: real vs shuffles ==")
for name in ["voynich","latin","italian"]:
    toks, br = corpora[name]["tokens"], corpora[name]["page_breaks"]
    print(name, big_rep(toks,br), [big_rep(shuffle_within(toks, groups_for(name), s), br) for s in range(5)], flush=True)
# FW AUC with frequency only, and leave-one-out centroid
print("== function word AUC: log_freq only ==")
def auc(s, mask):
    pos=s[mask]; neg=s[~mask]; return float(sum((p>neg).sum()+0.5*(p==neg).sum() for p in pos)/(len(pos)*len(neg)))
for name, fw in [("latin",["et","in","non","est","cum","per","ad","de"]),("italian",["e","di","che","la","il","non","per","con"])]:
    b = build_bank(corpora[name]["tokens"], corpora[name]["page_breaks"]); types=sorted(b)
    mask=np.array([t in fw for t in types]); lf=np.array([b[t]["log_freq"] for t in types])
    print(name, "AUC log_freq alone", round(auc(lf,mask),4), "ranks by freq", {w:int((lf>b[w]["log_freq"]).sum())+1 for w in fw})
# split-half ARI variance
def split_half(tokens, page_breaks, seed):
    mid=len(tokens)//2
    cut=next(i for i in range(mid,len(tokens)) if tokens[i]["li"])
    b1=build_bank(tokens[:cut],[b for b in page_breaks if b<cut]); b2=build_bank(tokens[cut:],[b-cut for b in page_breaks if b>=cut])
    shared=sorted(set(b1)&set(b2)); X1,_,_=zmat(b1,shared); X2,_,_=zmat(b2,shared)
    return [round(float(adjusted_rand(kmeans(X1,seed=s)[0],kmeans(X2,seed=s)[0])),3) for s in seed], (X1,X2)
print("== split-half ARI across 8 kmeans seeds ==")
KS=[42,1,2,3,4,5,6,7]
for name in ["voynich","latin","italian","generated","shuffled"]:
    toks, br = corpora[name]["tokens"], corpora[name]["page_breaks"]
    a,_=split_half(toks,br,KS); print(name, a, "mean", round(np.mean(a),3), "sd", round(np.std(a),3), flush=True)
print("== ARI for 6 fresh within-page shuffles of Voynich (kmeans seed 42, and mean over 4 seeds) ==")
toks, br = corpora["voynich"]["tokens"], corpora["voynich"]["page_breaks"]
for s in range(6):
    a,_=split_half(shuffle_within(toks, groups_for("voynich"), 100+s), br, [42,1,2,3]); print("shuffle", s, a, round(np.mean(a),3), flush=True)
