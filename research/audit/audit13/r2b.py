import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, random, pathlib, collections, numpy as np
R = main_root()
src = (R/"scripts2/11_behavioral.py").read_text()
defs = src.split("# ---------------- run all corpora ----------------")[0].replace('OUT.mkdir(exist_ok=True)','')
ns = {"__file__": str(R/"scripts2/11_behavioral.py")}; exec(defs, ns)
build_bank, zmat, kmeans, ARI, corpora = ns["build_bank"], ns["zmat"], ns["kmeans"], ns["adjusted_rand"], ns["corpora"]
def sh(tokens, br, seeds=(42,1,2,3)):
    mid=len(tokens)//2; cut=next(i for i in range(mid,len(tokens)) if tokens[i]["li"])
    b1=build_bank(tokens[:cut],[b for b in br if b<cut]); b2=build_bank(tokens[cut:],[b-cut for b in br if b>=cut])
    s=sorted(set(b1)&set(b2)); X1,_,_=zmat(b1,s); X2,_,_=zmat(b2,s)
    return round(float(np.mean([ARI(kmeans(X1,seed=k)[0],kmeans(X2,seed=k)[0]) for k in seeds])),3)
def shuf(toks, seed):
    rng=random.Random(seed); out=[dict(t) for t in toks]; g=collections.defaultdict(list)
    for i,t in enumerate(toks): g[t["pg"]].append(i)
    for idxs in g.values():
        p=[(out[i]["w"],out[i]["u"]) for i in idxs]; rng.shuffle(p)
        for i,(w,u) in zip(idxs,p): out[i]["w"],out[i]["u"]=w,u
    return out
toks,br=corpora["voynich"]["tokens"],corpora["voynich"]["page_breaks"]
for feats in (["log_freq","topic_loyalty","line_init","line_final","para_init","left_div","right_div","ed1_family"],
              ["log_freq","topic_loyalty","left_div","right_div","ed1_family"],
              ["log_freq","topic_loyalty","ed1_family"]):
    ns["FEATURES"][:] = feats
    print(feats); print("  voynich", sh(toks,br), " shuffles", [sh(shuf(toks,200+s),br) for s in range(5)], flush=True)
