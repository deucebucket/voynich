import pathlib, random
exec(open("r2b.py").read().split("toks,br=corpora")[0])
def shufc(toks, seed, n=171):
    rng=random.Random(seed); out=[dict(t) for t in toks]
    for s in range(0,len(toks),n):
        idxs=list(range(s,min(s+n,len(toks)))); p=[(out[i]["w"],out[i]["u"]) for i in idxs]; rng.shuffle(p)
        for i,(w,u) in zip(idxs,p): out[i]["w"],out[i]["u"]=w,u
    return out
for feats in (["log_freq","topic_loyalty","line_init","line_final","para_init","left_div","right_div","ed1_family"],["log_freq","topic_loyalty","left_div","right_div","ed1_family"]):
    ns["FEATURES"][:] = feats; print(feats)
    for name in ("latin","italian"):
        toks=corpora[name]["tokens"]
        print("  ",name, sh(toks,[]), " own shuffles", [sh(shufc(toks,300+s),[]) for s in range(4)], flush=True)
