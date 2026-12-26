import sys, collections
W="."; sys.path.insert(0,W+"/scripts51")
import common51 as K
v=K.voynich(); lines=K.eligible_lines(v)
first=collections.Counter(); mid=collections.Counter(); nm=0
for idx in lines:
    first[tuple(v[idx[0]]["u"])]+=1
    for i in idx[1:-1]: mid[tuple(v[i]["u"])]+=1; nm+=1
n=len(lines)
tot_o=tot_e=0
for stem in ["aiin","ain","air","ar","or","ol","al","am","shedy","chedy","dy","y","edy"]:
    S=tuple(K.L._greedy(stem,K.L.MULTI)) if hasattr(K.L,"_greedy") else tuple(stem)
    fo=first[S]; fe=mid[S]/nm*n
    po=sum(c for u,c in first.items() if len(u)==len(S)+1 and u[1:]==S); pe=sum(c for u,c in mid.items() if len(u)==len(S)+1 and u[1:]==S)/nm*n
    print(f"{stem:6s} bare first {fo:4d} exp {fe:6.1f} | 1-unit+stem first {po:4d} exp {pe:6.1f} | family obs {fo+po:4d} exp {fe+pe:6.1f}")
    tot_o+=fo+po; tot_e+=fe+pe
print("total",tot_o,round(tot_e,1))
