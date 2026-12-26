import json, sys, numpy as np, collections
B=sys.argv[1]
s=json.load(open(f'{B}/results53/scores.json'))
M=s['metrics']; core=M[:23]
Ve=np.array([np.nan if s['voynich']['eval'][k] is None else s['voynich']['eval'][k] for k in M],float)
Vf=np.array([np.nan if s['voynich']['fit'][k] is None else s['voynich']['fit'][k] for k in M],float)
se=np.array([np.nan if s['sd_voynich_split']['eval'][k] is None else s['sd_voynich_split']['eval'][k] for k in M],float)
sf=np.array([np.nan if s['sd_voynich_split']['fit'][k] is None else s['sd_voynich_split']['fit'][k] for k in M],float)
z=(Ve-Vf)/np.sqrt(se**2+sf**2)
rep=np.abs(z)<=2
print("CEILING: Voynich FIT half scored against Voynich EVAL half (z uses both halves' split sd)")
print(" M1-M23 reproduced:",int(rep[:23].sum()),"of 23; all 34:",int(rep.sum()))
print(" failed:",[(k,round(float(Vf[i]),3),round(float(Ve[i]),3),round(float(z[i]),1)) for i,k in enumerate(M) if not rep[i]])
# stricter: sd of eval only (as simulators with sd_seed=0)
z2=(Ve-Vf)/se; print(" with sd_V(eval) only: M1-23",int((np.abs(z2[:23])<=2).sum()),"all34",int((np.abs(z2)<=2).sum()))
# recount round 53/54/58 headline counts from stored z
for r,names in ((53,['LG_grille','grille_cell_EO']),(54,['W_grilleF_noPO','W_verbLat','W_grilleF']),(58,['I_learn','V_orig','VOY_orig','VOY_learn','SEL_seq'])):
    sc=json.load(open(f'{B}/results{r}/scores.json'))
    for n in names:
        zz=sc['halves']['eval'][n]['z']
        c=sum(1 for k in core if zz[k] is not None and abs(zz[k])<=2)
        print(r,n,'recount M1-23 =',c,'stored',sc['halves']['eval'][n]['n_rep'])
# dependence of count on seed sd: recount with sd_seed removed (z*den/sdV)
for r,names in ((54,['W_grilleF_noPO','W_verbLat','W_grilleF','W_abbrIt']),(58,['I_learn','V_orig','VOY_orig','V_T8u_learn','SEL_seq'])):
    sc=json.load(open(f'{B}/results{r}/scores.json'))
    sdv=sc['sd_voynich_split']['eval']; V=sc['voynich']['eval']
    for n in names:
        h=sc['halves']['eval'][n]
        c=0; c3=0
        for k in core:
            m=h['mean'][k]; 
            if m is None or sdv[k] in (None,0): continue
            if abs((V[k]-m)/sdv[k])<=2: c+=1
            if abs((V[k]-m)/sdv[k])<=3: c3+=1
        print(r,n,'count using sd_V only (|z|<=2):',c,' (|z|<=3):',c3,' vs stored',h['n_rep'])
# round 58 per-seed joint match
sc=json.load(open(f'{B}/results58/scores.json')); sdv=sc['sd_voynich_split']['eval']; V=sc['voynich']['eval']
best=collections.defaultdict(lambda:(9e9,None))
allmax=collections.defaultdict(list)
for l in open(f'{B}/results58/fingerprints.jsonl'):
    r=json.loads(l)
    j=r['job']
    if j[0]!='sim' or j[3]!='eval' or 'fp' not in r: continue
    fp=r['fp']
    zs=[abs((V[k]-fp[k])/sdv[k]) for k in ('h2','ttr','wl_mean')]
    allmax[j[1]].append(max(zs))
    if max(zs)<best[j[1]][0]: best[j[1]]=(max(zs),(j[2],round(fp['h2'],3),round(fp['ttr'],3),round(fp['wl_mean'],2)))
print("R58 per-seed joint (h2,ttr,wl_mean) max|z| in sd_V units (sd_V eval: h2 %.3f ttr %.4f wl %.3f); Voynich %.3f %.3f %.2f"%(sdv['h2'],sdv['ttr'],sdv['wl_mean'],V['h2'],V['ttr'],V['wl_mean']))
for n,(m,info) in sorted(best.items(), key=lambda x:x[1][0])[:8]:
    print(' ',n,'best seed max|z|=%.1f'%m,info,'n seeds',len(allmax[n]),'median %.1f'%np.median(allmax[n]))
