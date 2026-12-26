import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json, random, pathlib, sys, collections, time
import numpy as np
R = main_root()
src = (R/"scripts/03b_solver.py").read_text()
head = src.split("OPT = slice")[0]
g = {"__file__": str(R/"scripts/03b_solver.py")}
exec(head, g)
quad_table, qscore, solve_bijective, freq_order = g["quad_table"], g["qscore"], g["solve_bijective"], g["freq_order"]
LA, tab_full, lidx = g["latin_alphabet"], g["latin_tab"], g["latin_idx"]
bede, caesar, dante = g["bede"], g["caesar"], g["dante"]
voy_stream = g["voy_stream"]
A = len(LA)
tab_c, _ = quad_table([caesar], LA)          # Caesar-only LM: Bede truly held out
fo_full = g["latin_freq_order"]; fo_c = freq_order([caesar], lidx)
OPT, EVAL = slice(0,9000), slice(30000,39000)
bl = [c for w in bede for c in w][:166388]
def enc_ids(letters, alphabet, seed=77):
    perm = alphabet[:]; random.Random(seed).shuffle(perm)
    enc = {c:i for i,c in enumerate(perm)}
    idx = {c:i for i,c in enumerate(alphabet)}
    ta = np.zeros(len(alphabet), dtype=np.int64)
    for c,i in enc.items(): ta[i] = idx[c]
    return [enc[c] for c in letters], ta
ids, ta = enc_ids(bl, LA)
def ref(tab, letters):
    s = np.array([lidx[c] for c in letters if c in lidx][30000:39000])
    return qscore(s, np.arange(A), tab, A)/9000
print("ref Bede heldout slice, full LM (Bede in training):", round(ref(tab_full, bl),3))
print("ref Bede heldout slice, Caesar-only LM:", round(ref(tab_c, bl),3))
print("ref Caesar slice, full LM:", round(ref(tab_full,[c for w in caesar for c in w]),3))
t=time.time()
for name, tab, fo in [("fullLM", tab_full, fo_full), ("caesarLM", tab_c, fo_c)]:
    for seed in range(1,9):
        ev, a, opt = solve_bijective(ids, LA, tab, OPT, EVAL, fo, seed=seed)
        print(name, "CONTROL seed", seed, "recov", int((a==ta).sum()), "heldout", round(ev/9000,3), "opt", round(opt,3), flush=True)
print("t", time.time()-t)
# Voynich multiple seeds
freq = collections.Counter(voy_stream)
top = [x for x,_ in freq.most_common(A)]; gid = {x:i for i,x in enumerate(top)}
vids = [gid[x] for x in voy_stream if x in gid]
for seed in range(1,7):
    ev, a, opt = solve_bijective(vids, LA, tab_full, OPT, EVAL, fo_full, seed=seed)
    print("VOY seed", seed, "heldout", round(ev/9000,3), "opt", round(opt,3), flush=True)
# random-key floor on control and voynich
rng = np.random.default_rng(0)
for k in range(3):
    ra = rng.permutation(A)
    print("random key: control", round(qscore(np.array(ids[EVAL]),ra,tab_full,A)/9000,3), "voy", round(qscore(np.array(vids[EVAL]),ra,tab_full,A)/9000,3))
# wrong-language positive: Dante (Italian) substitution-encrypted, solved against LATIN model
dl = [c for w in dante for c in w if c in lidx][:166388]
dids, dta = enc_ids(dl, LA, seed=78)
for seed in (1,2,3):
    ev, a, opt = solve_bijective(dids, LA, tab_full, OPT, EVAL, fo_full, seed=seed)
    print("ITALIAN-under-LATIN-model seed", seed, "recov", int((a==dta).sum()), "heldout", round(ev/9000,3), flush=True)
print("Dante plaintext under Latin model:", round(qscore(np.array([lidx[c] for c in dl][30000:39000]), np.arange(A), tab_full, A)/9000,3))
