import os, sys, json, time, random
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
B=sys.argv[1]; sys.path.insert(0,B+"/scripts58")
import numpy as np
import common58 as K58
K53=K58.K53 if hasattr(K58,"K53") else __import__("common53")
t0=time.time()
voy=K53.K.voynich(); fit=K53.subset(voy,"fit"); ev=K53.subset(voy,"eval")
sm=K58.fit_space_model(fit)
e=K58.eval_space_model(sm,ev); f=K58.eval_space_model(sm,fit)
print("R58 space model reproduced: AUC fit %.3f eval %.3f | F1 eval %.3f | len pred/true %.2f/%.2f | sec %d"%(f["auc"],e["auc"],e["word_f1"],e["mean_word_len_pred"],e["mean_word_len_true"],time.time()-t0),flush=True)
st=json.load(open(B+"/results58/scores.json"))["space_eval"]
print("  stored:",{k:{h:round(st[k][h]["auc"],3) for h in ("fit","eval")} for k in ("model","baseline_len_only")})
# no-length variant: zero out the N features (context only), and deterministic greedy decode (p>=0.5) without teacher forcing
model=K58.SpaceModel(sm)
rows,lines=K58.gap_rows(ev)
idxN=[i for k,i in model.index.items() if k[0]=="N"]
w=list(model.w); 
import math
def prob_noN(a,b,c):
    fs=K58._feats(a,b,c,1,model.index)[:4]
    z=model.w[model.F]+sum(model.w[j] for j in fs if j>=0)+np.mean([model.w[i] for i in idxN])
    return 1/(1+math.exp(-z))
p=[prob_noN(a,b,c) for a,b,c,ns,_ in rows]; y=[r[4] for r in rows]
print("  context-only (length feature replaced by its mean weight) EVAL gap AUC %.3f"%K58.auc(p,y))
tp=npred=ntrue=0
for ws in lines:
    units=[u for w_ in ws for u in w_]
    pred=[];cur=[];ns=0
    for i,u in enumerate(units):
        cur.append(u);ns+=1
        if i+1<len(units) and model.prob(units[i-1] if i>0 else "^",u,units[i+1],ns)>=0.5:
            pred.append(cur);cur=[];ns=0
    if cur: pred.append(cur)
    def spans(seq):
        s=set();i=0
        for w_ in seq: s.add((i,i+len(w_))); i+=len(w_)
        return s
    a,b=spans(pred),spans(ws); tp+=len(a&b);npred+=len(a);ntrue+=len(b)
pr,rc=tp/npred,tp/ntrue
print("  greedy (p>=0.5, free-running) EVAL word-token F1 %.3f (P %.3f R %.3f); boundary-level acc:"%(2*pr*rc/(pr+rc),pr,rc), "sec",round(time.time()-t0))
