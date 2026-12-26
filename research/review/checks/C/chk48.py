import sys,json,collections
W=sys.argv[1]; sys.path.insert(0,W+"/scripts10"); import lib10 as L
a=L.load_corpus("voynich_all",version="10b")
pw=collections.defaultdict(collections.Counter)
for t in a:
    if t.get("lt")=="paragraph": pw[t["pg"]][t["w"]]+=1
r=json.load(open(W+"/results48/repeats.json"))
n=h=0; anyw=0
for l in r["links"]:
    ws=l.get("label_words") or []
    if not ws or l["herbal_page"] not in pw: continue
    n+=1; h+= any(pw[l["herbal_page"]][w]>0 for w in ws)
print("links with labels+text",n,"hits",h)
# how many label words occur in ANY paragraph text anywhere / on the own pharma page text
allw=collections.Counter(); [allw.update(c) for c in pw.values()]
lw=[w for l in r["links"] for w in (l.get("label_words") or [])]
print("label words",len(lw),"in any paragraph text:",sum(allw[w]>0 for w in lw), "hapax-absent:",sum(allw[w]==0 for w in lw))
