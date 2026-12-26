import random, collections, json, sys
import strip71 as s
C = s.corpora
def run(words, breaks, label, inv=None):
    pre, suf = inv if inv else (s.top_affixes(words,"pre"), s.top_affixes(words,"suf"))
    cores=[s.strip_word(w,pre,suf)[0] for w in words]
    b=s.stream_metrics(words,breaks); c=s.stream_metrics(cores,breaks)
    print(f"{label:28s} base H2 {b['H2']} div {b['neighbor_div_median']} 1ed {b['one_edit_pct']} len {b['mean_len']} | cores H2 {c['H2']} div {c['neighbor_div_median']} 1ed {c['one_edit_pct']} len {c['mean_len']} types {c['n_types']}")
    return cores,(pre,suf)
def shuffle_within(words, breaks, seed):
    rng=random.Random(seed); out=[]; bs=[0]+sorted(breaks)+[len(words)]
    for a,b in zip(bs,bs[1:]):
        seg=list(words[a:b]); rng.shuffle(seg); out+=seg
    return out
for name in ["voynich","latin","italian"]:
    toks=C[name]["tokens"]; br=C[name]["page_breaks"]
    words=[tuple(t["u"]) for t in toks]
    print(name, "n page_breaks", len(br))
    run(words,br,name)
    for seed in (1,2,3):
        run(shuffle_within(words,br,seed),br,f"{name} shuffled s{seed}")
# positive control: Latin + synthetic affix layer
lat=[tuple(t["u"]) for t in C["latin"]["tokens"]]; br=C["latin"]["page_breaks"]
P=[("q","o"),("o",),("c","h"),("d",),("s","h"),("o","t")]; PW=[30,25,20,10,8,7]
Sx=[("d","y"),("i","n"),("e","y"),("o","l"),("a","r"),("y",),("a","l"),("o","r")]; SW=[25,20,15,10,10,8,6,6]
for mode in ("random","deterministic"):
    rng=random.Random(7); memo={}
    enc=[]
    for w in lat:
        if mode=="deterministic":
            if w not in memo: memo[w]=(rng.choices(P,PW)[0],rng.choices(Sx,SW)[0])
            p,sf=memo[w]
        else:
            p,sf=rng.choices(P,PW)[0],rng.choices(Sx,SW)[0]
        enc.append(p+w+sf)
    cores,(pre,suf)=run(enc,br,f"LATIN+affix layer ({mode})")
    print("   learned pre:",["".join(x) for x in pre]); print("   learned suf:",["".join(x) for x in suf])
    exact=sum(1 for c,w in zip(cores,lat) if c==w)/len(lat)
    print(f"   cores exactly == original Latin word: {100*exact:.1f}%")
    run(shuffle_within(enc,br,5),br,f"   same, shuffled")
    # oracle strip
    run(enc,br,"   oracle inventory",inv=(P,Sx))
