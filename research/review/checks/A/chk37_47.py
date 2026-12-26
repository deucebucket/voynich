import os, sys, json, time, importlib.util
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
B=sys.argv[1]; sys.path.insert(0,B+"/scripts47"); sys.path.insert(0,B+"/scripts37")
import numpy as np
import common47 as C47
C=C47.C
t0=time.time()
voy=C.voynich()
# --- round 47 A2 / A5 / A3
spec=importlib.util.spec_from_file_location("le47",B+"/scripts47/471_lineend.py"); le=importlib.util.module_from_spec(spec)
le.__name__="le47"; spec.loader.exec_module(le)
rows=C47.line_table(voy)
le.N_PERM=500; le.N_BOOT=200
r=le.a2(rows)
st=json.load(open(B+"/results47/lineend.json"))
print("R47 A2 reproduced: obs %.4f z %.2f n %d Gshare %.3f"%(r["obs"],r["z"],r["n_lines"],r["G_share"]), "sec",round(time.time()-t0),flush=True)
def find(d,key,path=""):
    out=[]
    if isinstance(d,dict):
        for k,v in d.items():
            if k==key: out.append((path+"/"+k,v))
            out+=find(v,key,path+"/"+k)
    return out
for k in ("z","len_z","len_ratio_first_over_mid","PR_LF","PR_MID"):
    print("  stored",k,[(p,round(v,3) if isinstance(v,float) else v) for p,v in find(st,k)][:6])
r5=le.a5(voy,rows,n_perm=200)
print("R47 A5 reproduced: ratio %.3f null %.3f z %.1f gallows_z %.2f"%(r5["len_ratio_first_over_mid"],r5["len_null_mean"],r5["len_z"],r5["gallows_z"]),flush=True)
rec=le.positions(voy,rows); r4=le.a4(rec)
print("R47 A4 reproduced: PR_LF %.3f PR_MID %.3f diff %.3f ci %s dep %s"%(r4["PR_LF"],r4["PR_MID"],r4["diff"],r4["ci95_diff"],{k:round(v["ratio"],2) for k,v in r4["full_form_depletion"].items()}),flush=True)
# A1 image
try:
    r1,recs=le.a1.__wrapped__(voy,rows) if hasattr(le.a1,"__wrapped__") else (None,None)
except Exception as e: r1=None
il=le.image_lines(voy,rows); recs=[x for x in il if x["indent"]<=3.0]
lab=np.array([x["cls"] for x in recs]); gap=np.array([x["gap"] for x in recs]); pages=[x["pg"] for x in recs]
rr=C47.perm_within_page(lambda l:le.diff_mean(gap,l),lab,pages,1000,4711)
print("R47 A1 reproduced: n %d G %d obs %.2f null %.2f z %.2f p %.3f"%(len(recs),(lab=="G").sum(),rr["obs"],rr["null_mean"],rr["z"],rr["p_two_sided"]),flush=True)
# sensitivity: per-page centred gap, G vs non-G (Y pooled with O), and m-only vs n-only
lab2=np.where(lab=="G","G","O"); rr2=C47.perm_within_page(lambda l:le.diff_mean(gap,l),lab2,pages,1000,4712)
print("   sensitivity G vs all other lines: obs %.2f z %.2f p %.3f"%(rr2["obs"],rr2["z"],rr2["p_two_sided"]))
gl=np.array([x["gap_loc"] for x in recs]); rr3=C47.perm_within_page(lambda l:le.diff_mean(gl,l),lab2,pages,1000,4713)
print("   sensitivity local edge, G vs all other: obs %.2f z %.2f p %.3f"%(rr3["obs"],rr3["z"],rr3["p_two_sided"]))
# --- round 37 fingerprint deterministic entries
s37=json.load(open(B+"/results37/scores.json"))["voynich"]
fp=C.fingerprint(voy,seed=0,battery=False,n_perm_twin=2,n_perm_t1=10)
for k in ("h1","h2","ttr","hapax","wl_mean","wl_sd","zipf","dbl_ratio","near_ratio","lf_enriched","li_enriched","qo_o_share","ch_sh_share","pfirst_once","lfirst_js","llast_js","lf_unit_max"):
    print("R37 %-12s stored %.4f reproduced %.4f"%(k,s37[k],fp[k]))
print("sec",round(time.time()-t0))
