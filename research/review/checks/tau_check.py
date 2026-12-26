"""Spot check of the round-15b gate from stored battery rows (no battery rerun).
usage: python3 -B review/checks/tau_check.py [repo]  (needs data15/manifest15.json, which is not in git)"""
import sys, os, json, itertools
os.environ["OMP_NUM_THREADS"] = "1"; sys.dont_write_bytecode = True
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, R + "/scripts15b"); sys.path.insert(0, R + "/scripts10")
import numpy as np
import w15b as W
from world import rank as K
full = K.load_stage("full"); man = W.load_manifest()
base = [n for n, m in man.items() if not m["variant_of"]]
fb = {n: K.vec(full[(n, "none", "full")]["features"]) for n in base if (n, "none", "full") in full}
V = K.vec(full[("voynich", "none", "full")]["features"]); s = K.scale(list(fb.values())); w = W.W8
tp = {a + "|" + b: K.dist(fb[a], fb[b], s, w) for a, b in K.SAME_LANGUAGE_PAIRS}
tau = max(tp.values())
lang = lambda a: K.LANGUAGE_OF.get(a, a)
diff = [K.dist(fb[a], fb[b], s, w) for a, b in itertools.combinations(fb, 2) if lang(a) != lang(b)]
nn = {a: min(K.dist(fb[a], fb[b], s, w) for b in fb if b != a and lang(a) != lang(b)) for a in fb}
rk = K.ranking(V, fb, s, w)
out = dict(n_pool=len(fb), tau=tau, tau_pairs=tp, tau_second_largest=sorted(tp.values())[-2],
           voynich_nearest=rk[:3],
           share_different_language_pairs_within_tau=float(np.mean(np.array(diff) <= tau)),
           n_languages_with_a_different_language_within_tau=int(sum(v <= tau for v in nn.values())),
           share_within_0p39=float(np.mean(np.array(diff) <= sorted(tp.values())[-2])),
           n_languages_with_a_different_language_within_0p39=int(sum(v <= sorted(tp.values())[-2] for v in nn.values())))
print(json.dumps(out, indent=1)); json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + "/tau_check.json", "w"), indent=1)
