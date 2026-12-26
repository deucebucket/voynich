#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 142 (Round 25b) shared utilities for #161: intrinsic word-structure symbol muting."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import json
import math
import pathlib
import sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results142"
RES.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(WT / "scripts140"))
import common140 as K140  # noqa: E402


def load_control_languages(max_n=34873):
    """Load exact same 3 control languages as Round 25: latin_bede, italian_dante, english (UD-EWT)."""
    c10 = json.load(open(MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]
    out = {}
    for k in ("latin_bede", "italian_dante"):
        obj = c10[k]
        toks = [t["w"].lower() if isinstance(t, dict) else str(t).lower()
                for t in (obj["tokens"] if isinstance(obj, dict) else obj)]
        out[k] = [w for w in toks if w.isalpha()][:max_n]

    eng = []
    ewt_p = MAIN_REPO / "data11" / "raw" / "UD_English-EWT" / "en_ewt-ud-train.conllu"
    for line in open(ewt_p, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        c = line.split("\t")
        if "-" in c[0] or "." in c[0]:
            continue
        w = "".join(ch for ch in c[1].lower() if "a" <= ch <= "z")
        if w:
            eng.append(w)
        if len(eng) >= max_n:
            break
    out["english"] = eng
    return out


def eval_split_and_del_mid(unit_lists, min_interior=50, min_attest_freq=3, seed=14201):
    """For every unit g with >= min_interior interior occurrences, compute:
      - Mode 1 (M_SPLIT): both_attest(g), rand_split_attest(g), excess_split(g)
      - Mode 2 (M_DEL_MID): del_attest(g), rand_del_attest(g), excess_del_mid(g)
    """
    rng = np.random.default_rng(seed)
    # Word tuple counts for exact unit-level lexicon attestation
    w_tuples = [tuple(u) for u in unit_lists]
    w_cnt = collections.Counter(w_tuples)
    attested = {wt for wt, c in w_cnt.items() if c >= min_attest_freq}

    # Index interior occurrences per unit
    by_g = collections.defaultdict(list)  # g -> list of (wt, pos)
    for wt in w_tuples:
        m = len(wt)
        if m < 3:
            continue
        for i in range(1, m - 1):
            by_g[wt[i]].append((wt, i))

    res_split = {}
    res_del = {}
    for g, occs in sorted(by_g.items()):
        if len(occs) < min_interior:
            continue
        # Exclude words containing g from the split-target lexicon (for strict non-g attestation!)
        att_no_g = {wt for wt in attested if g not in wt}
        n_both = n_both_rand = n_rand_tot = 0
        n_both2 = n_both2_rand = 0
        n_del = n_del_rand = 0
        for wt, pos in occs:
            m = len(wt)
            # Split at pos
            if wt[:pos] in att_no_g and wt[pos + 1:] in att_no_g:
                n_both += 1
                if pos >= 2 and (m - pos - 1) >= 2:
                    n_both2 += 1
            # Delete at pos
            w_d = wt[:pos] + wt[pos + 1:]
            if w_d != wt and w_d in attested:
                n_del += 1
            if m >= 4:
                alt_js = [j for j in range(1, m - 1) if j != pos]
                j = alt_js[int(rng.integers(0, len(alt_js)))]
                if wt[:j] in att_no_g and wt[j + 1:] in att_no_g:
                    n_both_rand += 1
                    if j >= 2 and (m - j - 1) >= 2:
                        n_both2_rand += 1
                if (wt[:j] + wt[j + 1:]) in attested:
                    n_del_rand += 1
                n_rand_tot += 1

        if n_rand_tot < len(occs):
            len3 = [wt for wt in w_tuples if len(wt) == 3]
            need = len(occs) - n_rand_tot
            if len3 and need > 0:
                idxs = rng.integers(0, len(len3), size=need)
                for ii in idxs:
                    wt3 = len3[int(ii)]
                    if wt3[:1] in att_no_g and wt3[2:] in att_no_g:
                        n_both_rand += 1
                    if (wt3[:1] + wt3[2:]) in attested:
                        n_del_rand += 1
                    n_rand_tot += 1

        ba = n_both / len(occs)
        br = n_both_rand / max(1, n_rand_tot)
        ba2 = n_both2 / len(occs)
        br2 = n_both2_rand / max(1, n_rand_tot)
        da = n_del / len(occs)
        dr = n_del_rand / max(1, n_rand_tot)
        res_split[g] = {
            "n_interior": len(occs),
            "both_attest": round(ba, 4),
            "rand_split_attest": round(br, 4),
            "excess_split": round(ba - br, 4),
            "both_attest_ge2u": round(ba2, 4),
            "rand_split_ge2u": round(br2, 4),
            "excess_split_ge2u": round(ba2 - br2, 4),
        }
        res_del[g] = {
            "n_interior": len(occs),
            "del_attest": round(da, 4),
            "rand_del_attest": round(dr, 4),
            "excess_del_mid": round(da - dr, 4),
        }
    return res_split, res_del


def eval_strip_edge(unit_lists, min_edge=50, min_attest_freq=3, seed=14202):
    """Mode 3 (M_STRIP_EDGE): separately for word-initial and word-final units g, compute:
      - edge_attest(g): fraction of tokens where stripping g leaves an attested standalone word (freq >= 3)
      - ppmi_sub(g): mean PPMI (left_word, right_word) cosine between (w, stem) across attested pairs (freq >= 10)
        compared to random-pair baseline null!
    """
    w_strs = ["".join(u) for u in unit_lists]
    w_tuples = [tuple(u) for u in unit_lists]
    w_cnt = collections.Counter(w_tuples)
    attested = {wt for wt, c in w_cnt.items() if c >= min_attest_freq}

    # Build PPMI word-context matrix once
    v_idx, cnt_s, ppmi_n = K140.build_ppmi_word_context(w_strs, min_freq=10, top_ctx=500)
    # Estimate random-pair PPMI baseline
    rng = np.random.default_rng(seed)
    vlist = list(v_idx.values())
    rand_cos = []
    if len(vlist) >= 10:
        for _ in range(1000):
            a = vlist[int(rng.integers(0, len(vlist)))]
            b = vlist[int(rng.integers(0, len(vlist)))]
            if a != b:
                rand_cos.append(float(ppmi_n[a] @ ppmi_n[b]))
    rand_ppmi_mean = float(np.mean(rand_cos)) if rand_cos else 0.0

    out = {"initial": {}, "final": {}, "rand_ppmi_mean": round(rand_ppmi_mean, 4)}
    for side in ("initial", "final"):
        by_g = collections.defaultdict(list)
        for wt in w_tuples:
            if len(wt) < 2:
                continue
            g = wt[0] if side == "initial" else wt[-1]
            stem = wt[1:] if side == "initial" else wt[:-1]
            by_g[g].append((wt, stem))

        for g, occs in sorted(by_g.items()):
            if len(occs) < min_edge:
                continue
            n_att = sum(1 for _, st in occs if st in attested)
            ea = n_att / len(occs)
            # Unique (w, stem) pairs both in PPMI vocab
            pairs = sorted({("".join(wt), "".join(st)) for wt, st in occs if "".join(wt) in v_idx and "".join(st) in v_idx})
            if pairs:
                cos_vals = [float(ppmi_n[v_idx[a]] @ ppmi_n[v_idx[b]]) for a, b in pairs]
                m_cos = float(np.mean(cos_vals))
            else:
                m_cos = 0.0
            out[side][g] = {
                "n_edge": len(occs),
                "edge_attest": round(ea, 4),
                "n_ppmi_pairs": len(pairs),
                "ppmi_sub": round(m_cos, 4),
                "ppmi_ratio_vs_rand": round(m_cos / max(1e-6, rand_ppmi_mean), 2),
            }
    return out
