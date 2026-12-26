import json,sys,collections,random,re
W=sys.argv[1]
rows=[json.loads(l) for l in open(W+"/data/eva_words.jsonl")]
isot=lambda w: w[:2] in ("ot","ok")
ZOD=lambda p: re.match(r"f7[0-3]",p) is not None
rings=collections.OrderedDict()
for r in rows:
    if r["line_type"]=="circle": rings.setdefault(r["line_id"],[]).append(r)
rings={k:v for k,v in rings.items() if len(v)>=5 and k not in("f57v:3","f57v:5")}
for grp,f in (("zod",ZOD),("non",lambda p: not ZOD(p))):
    rs=[v for k,v in rings.items() if f(v[0]["page_id"])]
    obs=sum(isot(v[0]["word"]) for v in rs); exp=sum(sum(isot(x["word"]) for x in v)/len(v) for v in rs)
    # second word, as position control
    o2=sum(isot(v[1]["word"]) for v in rs)
    rng=random.Random(1); nul=[sum(isot(rng.choice(v)["word"]) for v in rs) for _ in range(5000)]
    print(grp,len(rs),"first ot/ok",obs,"exp",round(exp,1),"p",(1+sum(n>=obs for n in nul))/5001,"second-word",o2)
# control: paragraph-text lines: line-initial ot/ok vs own-line draw; by zodiac-page vs others (and section)
by=collections.defaultdict(lambda:collections.OrderedDict())
for r in rows:
    if r["line_type"]=="paragraph": by[r["section"]].setdefault(r["line_id"],[]).append(r)
for sec,ls in by.items():
    ls=[v for v in ls.values() if len(v)>=5]
    if len(ls)<20: continue
    obs=sum(isot(v[0]["word"]) for v in ls); exp=sum(sum(isot(x["word"]) for x in v)/len(v) for v in ls)
    print("para",sec,len(ls),"line-initial ot/ok",obs,"exp",round(exp,1),"ratio",round(obs/exp,2))
# other line types
by=collections.defaultdict(lambda:collections.OrderedDict())
for r in rows:
    by[r["line_type"]].setdefault(r["line_id"],[]).append(r)
for lt,ls in by.items():
    ls=[v for v in ls.values() if len(v)>=5]
    if len(ls)<5: continue
    obs=sum(isot(v[0]["word"]) for v in ls); exp=sum(sum(isot(x["word"]) for x in v)/len(v) for v in ls)
    print("type",lt,len(ls),obs,round(exp,1))
