import sys, importlib.util, collections, random
W=sys.argv[1]; sys.path.insert(0,W+"/scripts42")
import common42 as C
spec=importlib.util.spec_from_file_location("m423",W+"/scripts42/423_codicology.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
zh,lv=m.leaves()
bif=collections.OrderedDict(); bifL=collections.OrderedDict(); bifI=collections.OrderedDict()
for (q,b,f),rows in lv.items():
    bif.setdefault((q,b),[]).append(m.leaf_hand(rows))
    ls=collections.Counter(r[2] for r in rows if r[2]); bifL.setdefault((q,b),[]).append(ls.most_common(1)[0][0] if ls else None)
    is_=collections.Counter(r[3] for r in rows if r[3]); bifI.setdefault((q,b),[]).append(is_.most_common(1)[0][0] if is_ else None)
print("hand", m.perm_agree(bif,n_perm=2000))
print("lang", m.perm_agree(bifL,n_perm=2000))
print("illus", m.perm_agree(bifI,n_perm=2000))
# hand agreement among bifolia where language agrees and quire has >1 hand within that language
n=a=0; mixedlang=0
for k,hs in bif.items():
    if None in hs or len(hs)!=2: continue
    if bifL[k][0]!=bifL[k][1]: mixedlang+=1
print("bifolia with differing language across leaves:", mixedlang)
# quires with >1 hand within the same language
byq=collections.defaultdict(set)
for k,hs in bif.items():
    for h,l in zip(hs,bifL[k]):
        if h: byq[k[0]].add((l,h))
print({q:sorted(v,key=str) for q,v in byq.items() if len({h for _,h in v})>1})
