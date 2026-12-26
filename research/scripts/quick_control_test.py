#!/usr/bin/env python3
"""Fast sanity check: does the fixed solver recover the control key?"""
import json, random, pathlib, sys, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).parent / "03b_solver.py")
# don't exec the whole module (it runs everything); instead copy minimal pieces by exec of defs only
src = (pathlib.Path(__file__).parent / "03b_solver.py").read_text()
head = src.split("OPT = slice")[0]
g = {"__file__": str(pathlib.Path(__file__).parent / "03b_solver.py")}
exec(head, g)
quad_table, qscore, solve_bijective, freq_order = g["quad_table"], g["qscore"], g["solve_bijective"], g["freq_order"]
latin_alphabet, latin_tab, latin_idx = g["latin_alphabet"], g["latin_tab"], g["latin_idx"]
bede, caesar = g["bede"], g["caesar"]
latin_freq_order = g["latin_freq_order"]

bede_chunk, n = [], 0
for w in bede:
    bede_chunk.append(list(w)); n += len(w)
    if n >= 60000: break
bede_letters = [c for w in bede_chunk for c in w]
perm = latin_alphabet[:]
random.Random(77).shuffle(perm)
enc = {c: i for i, c in enumerate(perm)}
true_assign = np.zeros(len(latin_alphabet), dtype=np.int64)
for c, i in enc.items():
    true_assign[i] = latin_idx[c]
ids = [enc[c] for c in bede_letters]
ev, assign, opt = solve_bijective(ids, latin_alphabet, latin_tab, slice(0, 9000), slice(30000, 39000), latin_freq_order, rounds=8, seed=5)
rec = int(sum(1 for i in range(len(latin_alphabet)) if assign[i] == true_assign[i]))
print(f"key recovery {rec}/{len(latin_alphabet)}  held-out/char {ev/9000:.3f}")
print("decoded:", "".join(latin_alphabet[assign[s]] for s in ids[:150]))
print("true   :", "".join(bede_letters[:150]))
