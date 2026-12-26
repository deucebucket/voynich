"""Review check F1: headline Voynich metrics under corpus 10 and 10b (read-only).
usage: python3 -B review/checks/corpus_version_metrics.py [repo]"""
import sys,os,json
os.environ["OMP_NUM_THREADS"]="1"
W=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,W+"/scripts10")
sys.dont_write_bytecode=True
import lib10 as L, numpy as np
out={}
for ver in (None,"10b"):
    for view in ("voynich_running","voynich_all"):
        t=L.load_corpus(view,version=ver)
        wl=np.array([len(x["u"]) for x in t],float)
        lines={}
        for x in t: lines.setdefault((x["pg"],x["ln"]),[]).append(x)
        nl=len(lines)
        lf=[v[-1]["w"] for v in lines.values()]
        m_end=sum(1 for w in lf if w.endswith("m"))/nl
        li=[v[0]["w"] for v in lines.values()]
        npi=sum(1 for x in t if x.get("pi"))
        d=dict(n=len(t),h1=L.H1(t),h2=L.H2(t),ttr=L.type_token_ratio(t),hapax=L.hapax_share(t),wl_mean=wl.mean(),wl_sd=wl.std(),lines=nl,linefinal_m=m_end,par_init=npi,
               qo=sum(1 for x in t if x["w"].startswith("qo"))/len(t), ckh_per1000=1000*sum(x["u"].count("ckh") for x in t)/len(t),
               rare_units=sum(1 for x in t for u in x["u"] if u.startswith("@") or u=="'"), brk=sum(1 for x in t if x.get("brk")))
        out[f"{ver or '10'}|{view}"]={k:(round(float(v),4)) for k,v in d.items()}
        print(ver,view,out[f"{ver or '10'}|{view}"],flush=True)
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"corpus_version_metrics.json"),"w"),indent=1)
