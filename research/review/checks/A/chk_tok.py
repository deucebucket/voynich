import sys; B=sys.argv[1]; sys.path.insert(0,B+"/scripts10")
import lib10 as L
t=L.load_corpus("voynich_running",version="10b")
multi=sorted({u for x in t for u in x["u"] if len(u)>1 and not u.startswith("@")},key=len,reverse=True)
print("multi-letter units:",multi)
n=m=0
for idx in L.groups(t,"ln"):
    for a,b in zip(idx[:-1],idx[1:]):
        n+=1
        s1="".join(t[a]["u"]); s2="".join(t[b]["u"]); 
        hit=False
        for u in multi:
            for k in range(1,len(u)):
                if s1.endswith(u[:k]) and s2.startswith(u[k:]): hit=True
        m+=hit
print("within-line word gaps",n,"where a multi-letter unit could span the gap:",m,"(%.2f%%)"%(100*m/n))
