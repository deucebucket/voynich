#!/usr/bin/env python3
"""Round 4, part 1: signatures, families, position profiles, minimal pairs,
slot classes (union-find), consistency checks.

PRE-REGISTERED PREDICTIONS (stated before the numbers, per brief):
- Real text rarely repeats an exact shape: Latin/Dante signature families
  with >=3 members should be rare and cover a small fraction of units.
- A formulaic or generated text will have fat families: Voynich (and the
  fake, and possibly the shuffled control via its copied skeleton) should
  show larger families covering more units IF shape repetition is real.
- BUT: the shuffled control keeps Voynich's exact line skeleton and word
  multiset, so its SIGNATURE families are identical to Voynich's by
  construction; it can only discriminate at the minimal-pair level, where
  random word order should produce ~no exact frame matches. Any Voynich
  minimal-pair pattern that the shuffled control also produces is artifact.
- Grammar-like slot classes: small, stable across frames, aligned with
  round 2 behavioral clusters. Generator-stock classes: huge, mushy,
  frame-dependent, no behavioral alignment beyond frequency.
"""
import json, math, random, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common4 import load_corpora, line_units, paragraph_units, signature, BASE

corpora = load_corpora()
CORP = ["voynich", "italian", "latin", "generated", "shuffled"]

# ---------- units ----------
def get_units(tokens, kind):
    lines = line_units(tokens)
    if kind == "lines":
        return [[tokens[i]["u"] for i in seg] for seg in lines], \
               [[tokens[i]["w"] for i in seg] for seg in lines]
    _, paras = paragraph_units(tokens)
    units_u, units_w = [], []
    for para in paras:
        idxs = [i for li in para for i in lines[li]]
        units_u.append([tokens[i]["u"] for i in idxs])
        units_w.append([tokens[i]["w"] for i in idxs])
    return units_u, units_w

# ---------- 1+2. signatures, families, position profiles ----------
def family_stats(units_u, units_w):
    sig_of = [signature(u) for u in units_u]
    fams = collections.defaultdict(list)
    for ui, s in enumerate(sig_of):
        fams[s].append(ui)
    big = {s: m for s, m in fams.items() if len(m) >= 3}
    n_units = len(units_u)
    in_big = sum(len(m) for m in big.values())
    # position profiles over big families
    tot_pos = const_pos = 0
    var_distinct = []
    for s, members in big.items():
        L = s[0]
        for p in range(L):
            words = [units_w[m][p] for m in members]
            d = len(set(words))
            tot_pos += 1
            if d == 1: const_pos += 1
            else: var_distinct.append(d / len(members))
    top = sorted(big.items(), key=lambda kv: -len(kv[1]))[:5]
    return {
        "n_units": n_units,
        "n_signatures": len(fams),
        "n_families_ge3": len(big),
        "frac_units_in_families_ge3": round(in_big / n_units, 4) if n_units else 0.0,
        "largest_families": [{"sig": [s[0], list(s[1])], "members": len(m)} for s, m in top],
        "positions_in_big_families": tot_pos,
        "frac_positions_constant": round(const_pos / tot_pos, 4) if tot_pos else None,
        "mean_distinct_per_variable_position_norm": round(sum(var_distinct) / len(var_distinct), 4) if var_distinct else None,
    }, fams

# ---------- 3. minimal pairs + union-find ----------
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

def minimal_pairs(units_w):
    """Group units by (position, frame with that position masked). Units in a
    group are identical except possibly at that position. Returns:
    n_pairs (unit pairs differing at exactly that position), slot groups,
    per-pair word links, frame count per word pair."""
    groups = collections.defaultdict(list)  # (pos, masked tuple) -> [unit idx]
    for ui, words in enumerate(units_w):
        for p in range(len(words)):
            key = (p, tuple(words[:p]) + (None,) + tuple(words[p + 1:]))
            groups[key].append(ui)
    uf = UF()
    n_pairs = 0
    wordpair_frames = collections.Counter()   # frozenset({a,b}) -> # distinct frames
    slot_groups = []                          # (pos, masked, set of words)
    sig_of_word = collections.defaultdict(set)  # word -> signatures it swaps under
    sig_of_unit = [signature([list(w) for w in []]) for _ in []]  # placeholder
    for (p, masked), members in groups.items():
        if len(members) < 2: continue
        by_word = collections.Counter(units_w[m][p] for m in members)
        if len(by_word) < 2: continue
        tot = len(members)
        same = sum(c * (c - 1) // 2 for c in by_word.values())
        n_pairs += tot * (tot - 1) // 2 - same
        words_here = sorted(by_word)
        slot_groups.append({"pos": p, "frame": [x for x in masked], "words": words_here})
        for i in range(len(words_here)):
            for j in range(i + 1, len(words_here)):
                uf.union(words_here[i], words_here[j])
                wordpair_frames[frozenset((words_here[i], words_here[j]))] += 1
    classes = collections.defaultdict(list)
    for w in list(uf.p):
        classes[uf.find(w)].append(w)
    class_list = sorted((sorted(v) for v in classes.values()), key=lambda v: -len(v))
    return n_pairs, class_list, wordpair_frames, slot_groups, groups

def per_signature_classes(units_w):
    """Union-find built separately within each signature; returns
    word -> {signature: frozenset(class members)} for cross-signature check."""
    sigs = collections.defaultdict(list)
    for ui, words in enumerate(units_w):
        sigs[(len(words), tuple(len(w) for w in words))].append(ui)
    word_classes = collections.defaultdict(dict)
    for s, members in sigs.items():
        if len(members) < 2: continue
        groups = collections.defaultdict(list)
        for ui in members:
            words = units_w[ui]
            for p in range(len(words)):
                groups[(p, tuple(words[:p]) + (None,) + tuple(words[p + 1:]))].append(ui)
        uf = UF()
        for (p, masked), mem in groups.items():
            ws = {units_w[m][p] for m in mem}
            ws = sorted(ws)
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)):
                    uf.union(ws[i], ws[j])
        comp = collections.defaultdict(set)
        for w in list(uf.p): comp[uf.find(w)].add(w)
        for root, memberset in comp.items():
            if len(memberset) < 2: continue
            for w in memberset:
                word_classes[w][s] = frozenset(memberset)
    return word_classes

results = {"corpora": {}}
slot_data = {}   # kept for swap test + report details
for name in CORP:
    toks = corpora[name]["tokens"]
    entry = {}
    for kind in ["lines", "paragraphs"]:
        units_u, units_w = get_units(toks, kind)
        fs, fams = family_stats(units_u, units_w)
        entry[kind] = {"families": fs}
        if kind == "lines":
            n_pairs, class_list, wpf, slot_groups, _ = minimal_pairs(units_w)
            vocab = set(t["w"] for t in toks)
            covered = set(w for c in class_list for w in c)
            sizes = [len(c) for c in class_list]
            entry[kind]["minimal_pairs"] = {
                "n_minimal_pairs": n_pairs,
                "n_slot_groups": len(slot_groups),
                "n_classes": len(class_list),
                "class_sizes": sizes,
                "largest_classes": class_list[:10],
                "vocab_coverage": round(len(covered) / len(vocab), 4),
                "n_types_in_classes": len(covered),
                "n_types_total": len(vocab),
            }
            # consistency (a): word pairs swapping in >1 distinct frame
            multi = {tuple(sorted(k)): v for k, v in wpf.items() if v > 1}
            entry[kind]["consistency_a"] = {
                "word_pairs_swapping_in_gt1_frame": len(multi),
                "word_pairs_total": len(wpf),
                "max_frames_for_one_pair": max(wpf.values()) if wpf else 0,
                "examples": sorted(multi.items(), key=lambda kv: -kv[1])[:10],
            }
            slot_data[name] = {"classes": class_list, "units_w": units_w}
    results["corpora"][name] = entry
    print(f"{name}: lines fams>=3 {entry['lines']['families']['n_families_ge3']} "
          f"frac {entry['lines']['families']['frac_units_in_families_ge3']} "
          f"minpairs {entry['lines']['minimal_pairs']['n_minimal_pairs']} "
          f"classes {entry['lines']['minimal_pairs']['n_classes']}")

# ---------- consistency (b): class stability across signatures (Voynich + Dante) ----------
def jaccard(a, b): return len(a & b) / len(a | b) if a | b else 1.0
for name in ["voynich", "italian"]:
    toks = corpora[name]["tokens"]
    _, units_w = get_units(toks, "lines")
    wc = per_signature_classes(units_w)
    multi = {w: d for w, d in wc.items() if len(d) >= 2}
    jac = []
    for w, d in multi.items():
        sets = list(d.values())
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                jac.append(jaccard(sets[i], sets[j]))
    # null: pair each word's class set with a random other word's class set of similar size
    rng = random.Random(42)
    all_sets = [s for d in wc.values() for s in d.values()]
    null_jac = []
    for _ in range(min(2000, len(jac) * 2)):
        a, b = rng.choice(all_sets), rng.choice(all_sets)
        null_jac.append(jaccard(a, b))
    results["corpora"][name]["consistency_b"] = {
        "words_in_classes_under_ge2_signatures": len(multi),
        "mean_cross_signature_class_jaccard": round(sum(jac) / len(jac), 4) if jac else None,
        "null_random_pairing_jaccard": round(sum(null_jac) / len(null_jac), 4) if null_jac else None,
        "n_jaccard_pairs": len(jac),
    }
    print(f"{name} consistency_b: {results['corpora'][name]['consistency_b']}")

# ---------- consistency (c): slot classes vs round 2 behavioral clusters ----------
beh = json.load(open(BASE / "results2" / "behavioral_results.json"))
for name in ["voynich", "italian", "latin"]:
    labels = beh["corpora"][name]["labels"]
    classes = slot_data[name]["classes"] if name in slot_data else \
        results["corpora"][name]["lines"]["minimal_pairs"]["largest_classes"]
    # rebuild full class list for latin too (slot_data only kept for CORP lines run; latin included)
    classes = slot_data[name]["classes"]
    words = sorted({w for c in classes for w in c if w in labels})
    wset = set(words)
    cls_of = {}
    for ci, c in enumerate(classes):
        for w in c:
            if w in wset: cls_of[w] = ci
    words = [w for w in words if w in cls_of]
    same = tot = 0
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if cls_of[words[i]] == cls_of[words[j]]:
                tot += 1
                if labels[words[i]] == labels[words[j]]: same += 1
    obs = same / tot if tot else None
    rng = random.Random(7)
    cls_sizes = collections.Counter(cls_of.values())
    null_vals = []
    for _ in range(200):
        perm = words[:]; rng.shuffle(perm)
        fake_cls = {}
        k = 0
        for ci, sz in cls_sizes.items():
            for w in perm[k:k + sz]: fake_cls[w] = ci
            k += sz
        s2 = t2 = 0
        for i in range(len(words)):
            for j in range(i + 1, len(words)):
                if fake_cls[words[i]] == fake_cls[words[j]]:
                    t2 += 1
                    if labels[words[i]] == labels[words[j]]: s2 += 1
        if t2: null_vals.append(s2 / t2)
    results["corpora"][name]["consistency_c"] = {
        "n_words_in_both": len(words),
        "within_class_pairs": tot,
        "frac_same_behavioral_cluster_observed": round(obs, 4) if obs is not None else None,
        "frac_same_behavioral_cluster_null_mean": round(sum(null_vals) / len(null_vals), 4) if null_vals else None,
        "null_sd": round((sum((x - sum(null_vals) / len(null_vals)) ** 2 for x in null_vals) / len(null_vals)) ** 0.5, 4) if null_vals else None,
    }
    print(f"{name} consistency_c: {results['corpora'][name]['consistency_c']}")

out = BASE / "results4" / "frames.json"
out.parent.mkdir(exist_ok=True)
json.dump(results, open(out, "w"), indent=1)
# persist slot classes for the swap test
json.dump({n: d["classes"] for n, d in slot_data.items()},
          open(BASE / "results4" / "slot_classes.json", "w"), indent=1)
print("wrote", out)
