#!/usr/bin/env python3
"""Round 4, part 1b: context-filtered frame analysis.

WHY: the raw pass (30_frames.py) is dominated by a degenerate artifact.
Voynich has 947 one-word lines (illustration labels). A 1-word line has an
EMPTY frame, so all 1-word lines form one giant 'slot group' and union-find
chains 769 unrelated words into one 'class'. The shuffled control shows the
same giant class (682), proving artifact. The commutation test needs a frame:
primary analysis here restricts minimal pairs to lines of length >=3 (at
least 2 fixed frame words), with length >=4 as a sensitivity check. Family
stats are also recomputed on lines >=3 (the sentence-like subset).
Predictions unchanged from 30_frames.py.
"""
import json, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common4 import load_corpora, line_units, signature, BASE
sys.path.insert(0, str(BASE / "scripts4"))
from importlib import import_module
f30 = None  # reuse local defs by copying minimal pieces below

corpora = load_corpora()
CORP = ["voynich", "italian", "latin", "generated", "shuffled"]

class UF:
    def __init__(self): self.p = {}
    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb: self.p[ra] = rb

def get_lines(tokens):
    segs = line_units(tokens)
    return [[tokens[i]["w"] for i in seg] for seg in segs], \
           [[tokens[i]["u"] for i in seg] for seg in segs]

def family_stats(units_w, units_u):
    fams = collections.defaultdict(list)
    for ui, u in enumerate(units_u):
        fams[signature(u)].append(ui)
    big = {s: m for s, m in fams.items() if len(m) >= 3}
    tot_pos = const_pos = 0; var_norm = []
    for s, members in big.items():
        for p in range(s[0]):
            words = [units_w[m][p] for m in members]
            d = len(set(words)); tot_pos += 1
            if d == 1: const_pos += 1
            else: var_norm.append(d / len(members))
    return {"n_units": len(units_w), "n_signatures": len(fams),
            "n_families_ge3": len(big),
            "frac_units_in_families_ge3": round(sum(len(m) for m in big.values()) / len(units_w), 4) if units_w else 0,
            "frac_positions_constant": round(const_pos / tot_pos, 4) if tot_pos else None,
            "mean_distinct_per_variable_position_norm": round(sum(var_norm) / len(var_norm), 4) if var_norm else None,
            "largest_families": [{"sig": [s[0], list(s[1])], "members": len(m)}
                                 for s, m in sorted(big.items(), key=lambda kv: -len(kv[1]))[:5]]}

def minimal_pairs(units_w):
    groups = collections.defaultdict(list)
    for ui, words in enumerate(units_w):
        for p in range(len(words)):
            groups[(p, tuple(words[:p]) + (None,) + tuple(words[p + 1:]))].append(ui)
    uf = UF(); n_pairs = 0
    wpf = collections.Counter(); slot_groups = 0
    for (p, masked), members in groups.items():
        if len(members) < 2: continue
        by_word = collections.Counter(units_w[m][p] for m in members)
        if len(by_word) < 2: continue
        slot_groups += 1
        tot = len(members)
        n_pairs += tot * (tot - 1) // 2 - sum(c * (c - 1) // 2 for c in by_word.values())
        ws = sorted(by_word)
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                uf.union(ws[i], ws[j]); wpf[frozenset((ws[i], ws[j]))] += 1
    comp = collections.defaultdict(list)
    for w in list(uf.p): comp[uf.find(w)].append(w)
    class_list = sorted((sorted(v) for v in comp.values()), key=lambda v: -len(v))
    return n_pairs, class_list, wpf, slot_groups

results = {"corpora": {}}
classes_out = {}
for name in CORP:
    toks = corpora[name]["tokens"]
    lines_w, lines_u = get_lines(toks)
    vocab = set(t["w"] for t in toks)
    entry = {}
    for minlen in [3, 4]:
        uw = [l for l in lines_w if len(l) >= minlen]
        uu = [l for l in lines_u if len(l) >= minlen]
        n_pairs, class_list, wpf, sg = minimal_pairs(uw)
        covered = set(w for c in class_list for w in c)
        entry[f"minlen{minlen}"] = {
            "families": family_stats(uw, uu),
            "n_minimal_pairs": n_pairs, "n_slot_groups": sg,
            "n_classes": len(class_list),
            "class_sizes": [len(c) for c in class_list],
            "largest_classes": class_list[:10],
            "vocab_coverage": round(len(covered) / len(vocab), 4),
            "n_types_in_classes": len(covered),
            "consistency_a": {
                "word_pairs_swapping_in_gt1_frame": sum(1 for v in wpf.values() if v > 1),
                "word_pairs_total": len(wpf),
                "max_frames_for_one_pair": max(wpf.values()) if wpf else 0,
                "examples": [[sorted(k), v] for k, v in sorted(wpf.items(), key=lambda kv: -kv[1])[:10] if v > 1],
            },
        }
        if minlen == 3:
            classes_out[name] = class_list
    results["corpora"][name] = entry
    e3 = entry["minlen3"]
    print(f"{name} len>=3: units {e3['families']['n_units']} fams>=3 {e3['families']['n_families_ge3']} "
          f"frac {e3['families']['frac_units_in_families_ge3']} minpairs {e3['n_minimal_pairs']} "
          f"classes {e3['n_classes']} sizes {[len(c) for c in e3['largest_classes'][:5]]} cov {e3['vocab_coverage']}")
    e4 = entry["minlen4"]
    print(f"{name} len>=4: minpairs {e4['n_minimal_pairs']} classes {e4['n_classes']} cov {e4['vocab_coverage']}")

# consistency (b) on len>=3 lines
def per_signature_classes(units_w):
    sigs = collections.defaultdict(list)
    for ui, words in enumerate(units_w):
        sigs[(len(words), tuple(len(w) for w in words))].append(ui)
    wc = collections.defaultdict(dict)
    for s, members in sigs.items():
        if len(members) < 2: continue
        groups = collections.defaultdict(list)
        for ui in members:
            words = units_w[ui]
            for p in range(len(words)):
                groups[(p, tuple(words[:p]) + (None,) + tuple(words[p + 1:]))].append(ui)
        uf = UF()
        for (p, masked), mem in groups.items():
            ws = sorted({units_w[m][p] for m in mem})
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)): uf.union(ws[i], ws[j])
        comp = collections.defaultdict(set)
        for w in list(uf.p): comp[uf.find(w)].add(w)
        for root, ms in comp.items():
            if len(ms) < 2: continue
            for w in ms: wc[w][s] = frozenset(ms)
    return wc

import random
def jaccard(a, b): return len(a & b) / len(a | b) if a | b else 1.0
for name in ["voynich", "italian", "latin"]:
    toks = corpora[name]["tokens"]
    lines_w, _ = get_lines(toks)
    uw = [l for l in lines_w if len(l) >= 3]
    wc = per_signature_classes(uw)
    multi = {w: d for w, d in wc.items() if len(d) >= 2}
    jac = []
    for w, d in multi.items():
        sets = list(d.values())
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)): jac.append(jaccard(sets[i], sets[j]))
    rng = random.Random(42)
    all_sets = [s for d in wc.values() for s in d.values()]
    null_jac = [jaccard(rng.choice(all_sets), rng.choice(all_sets)) for _ in range(2000)] if all_sets else []
    results["corpora"][name]["consistency_b_len3"] = {
        "words_in_classes_under_ge2_signatures": len(multi),
        "mean_cross_signature_class_jaccard": round(sum(jac) / len(jac), 4) if jac else None,
        "null_random_pairing_jaccard": round(sum(null_jac) / len(null_jac), 4) if null_jac else None,
        "n_jaccard_pairs": len(jac)}
    print(name, "consistency_b_len3:", results["corpora"][name]["consistency_b_len3"])

# consistency (c) with len>=3 classes vs round 2 behavioral clusters
beh = json.load(open(BASE / "results2" / "behavioral_results.json"))
for name in ["voynich", "italian", "latin"]:
    labels = beh["corpora"][name]["labels"]
    classes = classes_out[name]
    cls_of = {}
    for ci, c in enumerate(classes):
        for w in c:
            if w in labels: cls_of[w] = ci
    words = sorted(cls_of)
    same = tot = 0
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if cls_of[words[i]] == cls_of[words[j]]:
                tot += 1
                if labels[words[i]] == labels[words[j]]: same += 1
    obs = same / tot if tot else None
    rng = random.Random(7)
    sizes = collections.Counter(cls_of.values())
    null_vals = []
    for _ in range(200):
        perm = words[:]; rng.shuffle(perm)
        fake = {}; k = 0
        for ci, sz in sizes.items():
            for w in perm[k:k + sz]: fake[w] = ci
            k += sz
        s2 = t2 = 0
        for i in range(len(words)):
            for j in range(i + 1, len(words)):
                if fake[words[i]] == fake[words[j]]:
                    t2 += 1
                    if labels[words[i]] == labels[words[j]]: s2 += 1
        if t2: null_vals.append(s2 / t2)
    mu = sum(null_vals) / len(null_vals) if null_vals else None
    sd = (sum((x - mu) ** 2 for x in null_vals) / len(null_vals)) ** 0.5 if null_vals else None
    results["corpora"][name]["consistency_c_len3"] = {
        "n_words_in_both": len(words), "within_class_pairs": tot,
        "frac_same_behavioral_cluster_observed": round(obs, 4) if obs is not None else None,
        "frac_same_behavioral_cluster_null_mean": round(mu, 4) if mu is not None else None,
        "null_sd": round(sd, 4) if sd is not None else None}
    print(name, "consistency_c_len3:", results["corpora"][name]["consistency_c_len3"])

json.dump(results, open(BASE / "results4" / "frames_filtered.json", "w"), indent=1)
json.dump(classes_out, open(BASE / "results4" / "slot_classes_len3.json", "w"), indent=1)
print("wrote results4/frames_filtered.json + slot_classes_len3.json")
