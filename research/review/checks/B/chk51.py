import sys, importlib.util, time, json, numpy as np
W="."
sys.path.insert(0,W+"/scripts51")
import common51 as K
def load(n,f):
    s=importlib.util.spec_from_file_location(n,W+"/scripts51/"+f); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A=load("li","511_lineinit.py"); B=load("alt","515_alternation.py")
v=K.voynich()
t=time.time(); r=A.a2(v,n_perm=200); print("VOY PSTRIP",{k:round(x,4) if isinstance(x,float) else x for k,x in r["PSTRIP"].items()}, r["PSTRIP_length_matched_expected"], time.time()-t)
zs=[]
for s in range(6):
    sh=K.L.shuffle_tokens(v,"within_page",7000+s)
    sh=K._finish(sh) if hasattr(K,"_finish") else sh
    rr=A.a2(sh,n_perm=200); zs.append(round(rr["PSTRIP"]["z"],2))
print("shuffle PSTRIP z over 6 seeds",zs, np.mean(zs))
pg=B.line_rows(v,B.first_unit); print("ALT lag1",B.repeat_test(pg,1,n_perm=300)); print("lag2",B.repeat_test(pg,2,n_perm=300))
a3=A.a3(v,n_perm=200); print({k:(round(a3[k]["obs"],4),round(a3[k]["null_mean"],4),round(a3[k]["z"],2)) for k in ("C1_MI","C2_join","C3_copy")})
