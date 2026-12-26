#!/usr/bin/env python3
"""Round 131 Step 1: Blind Controls Pilot for Label o-Register (#332).

Runs PC-QO2O, PC-CH2O, NC-SHUF-PAGES, and NC-PARA-SPLIT BEFORE scoring real Voynich label-paragraph pairs.
Writes results131/controls_pilot131.json.
"""
import collections
import json
import math
import pathlib
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
RES = WT / "results131"
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def load_pages():
    p_lab = collections.defaultdict(list)
    p_par = collections.defaultdict(list)
    p_par_lines = collections.defaultdict(lambda: collections.defaultdict(list))
    p_meta = {}
    corpus_freq = collections.Counter()
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            w = r["word"]
            p = r["page_id"]
            lt = r.get("locus_type") or ""
            corpus_freq[w] += 1
            p_meta[p] = (str(r["section"]), str(r["currier_language"]), str(r["hand"]))
            if len(lt) >= 2 and lt[1] == "L":
                p_lab[p].append(w)
            elif len(lt) >= 2 and lt[1] == "P":
                p_par[p].append(w)
                p_par_lines[p][r["line_id"]].append(w)
    both = sorted(set(p_lab) & set(p_par))
    # Build stratum groups (section, currier); merge singleton strata into section
    raw_strata = collections.defaultdict(list)
    for p in both:
        raw_strata[(p_meta[p][0], p_meta[p][1])].append(p)
    strata = collections.defaultdict(list)
    for (sec, cur), ps in raw_strata.items():
        key = (sec, cur) if len(ps) >= 2 else (sec, "ANY")
        strata[key].extend(ps)
    # If still singleton, put into ("ALL", "ANY")
    final_strata = collections.defaultdict(list)
    for k, ps in strata.items():
        key = k if len(ps) >= 2 else ("ALL", "ANY")
        final_strata[key].extend(ps)
    page_stratum = {}
    for k, ps in final_strata.items():
        for p in ps:
            page_stratum[p] = k
    return {
        "pages": both,
        "p_lab": {p: p_lab[p] for p in both},
        "p_par": {p: p_par[p] for p in both},
        "p_par_lines": {p: dict(p_par_lines[p]) for p in both},
        "p_meta": {p: p_meta[p] for p in both},
        "strata": dict(final_strata),
        "page_stratum": page_stratum,
        "corpus_freq": corpus_freq,
    }


def eval_variant_pairs(pages, lab_by_page, par_by_page, use_types=True):
    """Compute within-page o-X <-> {qo-X, ch-X} variant-pair rates across pages."""
    n_o = 0
    h_qo = 0
    h_ch = 0
    h_qoch = 0
    h_exact = 0
    n_o_nonverb = 0
    h_qo_nonverb = 0
    h_qoch_nonverb = 0
    n_par_qo = 0
    h_rev_qo = 0
    per_page = {}
    for p in pages:
        lws = lab_by_page[p]
        pws = par_by_page[p]
        par_set = set(pws)
        lab_set = set(lws)
        o_words = [w for w in (sorted(lab_set) if use_types else lws) if w.startswith("o") and len(w) >= 3]
        p_n = len(o_words)
        p_hqo = p_hch = p_hqoch = p_hex = 0
        for w in o_words:
            stem = w[1:]
            has_qo = ("qo" + stem) in par_set
            has_ch = ("ch" + stem) in par_set
            has_ex = w in par_set
            if has_qo:
                p_hqo += 1
            if has_ch:
                p_hch += 1
            if has_qo or has_ch:
                p_hqoch += 1
            if has_ex:
                p_hex += 1
            else:
                n_o_nonverb += 1
                if has_qo:
                    h_qo_nonverb += 1
                if has_qo or has_ch:
                    h_qoch_nonverb += 1
        n_o += p_n
        h_qo += p_hqo
        h_ch += p_hch
        h_qoch += p_hqoch
        h_exact += p_hex

        par_qo = sorted({w for w in par_set if w.startswith("qo") and len(w) >= 4})
        p_rev = sum(1 for w in par_qo if ("o" + w[2:]) in lab_set)
        n_par_qo += len(par_qo)
        h_rev_qo += p_rev
        per_page[p] = {
            "n_o": p_n, "h_qo": p_hqo, "h_qoch": p_hqoch, "h_exact": p_hex,
            "n_par_qo": len(par_qo), "h_rev_qo": p_rev,
        }
    return {
        "n_o": n_o,
        "P_qo": h_qo / max(1, n_o),
        "P_ch": h_ch / max(1, n_o),
        "P_qo_or_ch": h_qoch / max(1, n_o),
        "P_exact_share": h_exact / max(1, n_o),
        "n_o_nonverb": n_o_nonverb,
        "P_qo_excl_verbatim": h_qo_nonverb / max(1, n_o_nonverb),
        "P_qoch_excl_verbatim": h_qoch_nonverb / max(1, n_o_nonverb),
        "n_par_qo": n_par_qo,
        "P_rev_qo": h_rev_qo / max(1, n_par_qo),
        "per_page": per_page,
    }


def build_freq_len_pools(data):
    """Pool of o-initial label types grouped by (stratum, len_bin, log_freq_bin) for NULL_FREQ_LEN."""
    cf = data["corpus_freq"]
    pools_fine = collections.defaultdict(list)
    pools_stratum = collections.defaultdict(list)
    for p in data["pages"]:
        st = data["page_stratum"][p]
        for w in set(data["p_lab"][p]):
            if w.startswith("o") and len(w) >= 3:
                lb = len(w)
                fb = int(math.floor(math.log2(cf[w] + 1)))
                pools_fine[(st, lb, fb)].append((p, w))
                pools_stratum[st].append((p, w))
    return pools_fine, pools_stratum


def run_nulls(data, obs_lab_by_page, n_draws=1000, seed=131001, use_types=True):
    """Compute NULL_CROSS_PAGE (within-stratum page permutation) and NULL_FREQ_LEN."""
    rng = np.random.default_rng(seed)
    pages = data["pages"]
    par_by_page = data["p_par"]
    strata = data["strata"]

    # Pre-index par_sets for fast null evaluation
    par_sets = {p: set(par_by_page[p]) for p in pages}
    par_qo_sets = {p: sorted({w for w in par_sets[p] if w.startswith("qo") and len(w) >= 4}) for p in pages}

    # --- 1) NULL_CROSS_PAGE: permute label sets within each stratum
    lab_o_by_p = {}
    lab_all_by_p = {}
    for p in pages:
        lws = obs_lab_by_page[p]
        lab_all_by_p[p] = set(lws)
        lab_o_by_p[p] = [w for w in (sorted(set(lws)) if use_types else lws) if w.startswith("o") and len(w) >= 3]

    cp_qo = np.empty(n_draws, dtype=np.float64)
    cp_qoch = np.empty(n_draws, dtype=np.float64)
    cp_rev = np.empty(n_draws, dtype=np.float64)
    cp_qonv = np.empty(n_draws, dtype=np.float64)
    cp_qochnv = np.empty(n_draws, dtype=np.float64)

    for d in range(n_draws):
        n_o = h_qo = h_qoch = n_nv = h_qonv = h_qochnv = n_pqo = h_rev = 0
        for st, ps in strata.items():
            perm = rng.permutation(len(ps))
            for idx, p in enumerate(ps):
                src = ps[int(perm[idx])]
                pset = par_sets[p]
                ow = lab_o_by_p[src]
                n_o += len(ow)
                for w in ow:
                    stem = w[1:]
                    hq = ("qo" + stem) in pset
                    hc = ("ch" + stem) in pset
                    if hq:
                        h_qo += 1
                    if hq or hc:
                        h_qoch += 1
                    if w not in pset:
                        n_nv += 1
                        if hq:
                            h_qonv += 1
                        if hq or hc:
                            h_qochnv += 1
                lset = lab_all_by_p[src]
                pqo = par_qo_sets[p]
                n_pqo += len(pqo)
                for w in pqo:
                    if ("o" + w[2:]) in lset:
                        h_rev += 1
        cp_qo[d] = h_qo / max(1, n_o)
        cp_qoch[d] = h_qoch / max(1, n_o)
        cp_rev[d] = h_rev / max(1, n_pqo)
        cp_qonv[d] = h_qonv / max(1, n_nv)
        cp_qochnv[d] = h_qochnv / max(1, n_nv)

    # --- 2) NULL_FREQ_LEN: frequency- & length-matched o-Y drawn from other pages' labels in same stratum
    cf = data["corpus_freq"]
    pools_fine = collections.defaultdict(list)
    pools_len = collections.defaultdict(list)
    pools_st = collections.defaultdict(list)
    for p in pages:
        st = data["page_stratum"][p]
        for w in set(obs_lab_by_page[p]):
            if w.startswith("o") and len(w) >= 3:
                lb = len(w)
                fb = int(math.floor(math.log2(cf[w] + 1)))
                pools_fine[(st, lb, fb)].append((p, w))
                pools_len[(st, lb)].append((p, w))
                pools_st[st].append((p, w))

    # Precompute candidate lists per (page, word) excluding same page
    cands_per_slot = []
    for p in pages:
        st = data["page_stratum"][p]
        pset = par_sets[p]
        for w in lab_o_by_p[p]:
            lb = len(w)
            fb = int(math.floor(math.log2(cf[w] + 1)))
            cands = [cw for cp, cw in pools_fine[(st, lb, fb)] if cp != p]
            if len(cands) < 5:
                cands = [cw for cp, cw in pools_len[(st, lb)] if cp != p]
            if len(cands) < 5:
                cands = [cw for cp, cw in pools_st[st] if cp != p]
            if not cands:
                cands = [w]
            hq_arr = np.array([1 if ("qo" + cw[1:]) in pset else 0 for cw in cands], dtype=np.int8)
            hqoch_arr = np.array([1 if (("qo" + cw[1:]) in pset or ("ch" + cw[1:]) in pset) else 0 for cw in cands], dtype=np.int8)
            nv_arr = np.array([0 if cw in pset else 1 for cw in cands], dtype=np.int8)
            cands_per_slot.append((hq_arr, hqoch_arr, nv_arr))

    n_slots = len(cands_per_slot)
    fl_qo = np.zeros(n_draws, dtype=np.float64)
    fl_qoch = np.zeros(n_draws, dtype=np.float64)
    fl_qonv_num = np.zeros(n_draws, dtype=np.float64)
    fl_qochnv_num = np.zeros(n_draws, dtype=np.float64)
    fl_nv_den = np.zeros(n_draws, dtype=np.float64)
    for hq_arr, hqoch_arr, nv_arr in cands_per_slot:
        idx = rng.integers(0, len(hq_arr), size=n_draws)
        fl_qo += hq_arr[idx]
        fl_qoch += hqoch_arr[idx]
        nv = nv_arr[idx]
        fl_nv_den += nv
        fl_qonv_num += hq_arr[idx] * nv
        fl_qochnv_num += hqoch_arr[idx] * nv
    fl_qo /= max(1, n_slots)
    fl_qoch /= max(1, n_slots)
    fl_qonv = fl_qonv_num / np.maximum(1.0, fl_nv_den)
    fl_qochnv = fl_qochnv_num / np.maximum(1.0, fl_nv_den)

    return {
        "cross_page": {"P_qo": cp_qo, "P_qo_or_ch": cp_qoch, "P_rev_qo": cp_rev,
                       "P_qo_excl_verbatim": cp_qonv, "P_qoch_excl_verbatim": cp_qochnv},
        "freq_len": {"P_qo": fl_qo, "P_qo_or_ch": fl_qoch,
                     "P_qo_excl_verbatim": fl_qonv, "P_qoch_excl_verbatim": fl_qochnv},
    }


def p_ge(obs, null_arr):
    return float((np.sum(null_arr >= obs - 1e-12) + 1) / (len(null_arr) + 1))


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        val = min(1.0, max(prev, pvals[i] * (m - rank)))
        out[i] = val
        prev = val
    return out


def score_against_nulls(obs, nulls):
    res = {}
    for nname, nd in nulls.items():
        sub = {}
        keys = [k for k in ("P_qo", "P_qo_or_ch", "P_rev_qo") if k in nd]
        p_raw = []
        for k in nd:
            arr = nd[k]
            mu = float(arr.mean())
            sd = float(arr.std())
            p = p_ge(obs[k], arr)
            sub[k] = {
                "obs": round(float(obs[k]), 5),
                "null_mean": round(mu, 5),
                "null_sd": round(sd, 5),
                "diff": round(float(obs[k]) - mu, 5),
                "z": round((float(obs[k]) - mu) / (sd + 1e-12), 3),
                "p": round(p, 5),
            }
            if k in keys:
                p_raw.append((k, p))
        ph = holm([p for _, p in p_raw])
        for (k, _), hv in zip(p_raw, ph):
            sub[k]["p_holm"] = round(hv, 5)
        res[nname] = sub
    return res


def shuffle_labels_within_stratum(data, rng):
    out = {}
    for st, ps in data["strata"].items():
        perm = rng.permutation(len(ps))
        for i, p in enumerate(ps):
            out[p] = list(data["p_lab"][ps[int(perm[i])]])
    return out


def plant_respell(data, prefix, rate, rng):
    """Start from within-stratum shuffled labels; replace `rate` of each page's o-label types
    with `o + X` derived from a random `prefix + X` word in that page's paragraphs."""
    base = shuffle_labels_within_stratum(data, rng)
    out = {}
    plen = len(prefix)
    for p in data["pages"]:
        lws = list(base[p])
        par_pref = sorted({w for w in data["p_par"][p] if w.startswith(prefix) and len(w) >= plen + 2})
        if not par_pref:
            out[p] = lws
            continue
        new_lws = []
        for w in lws:
            if w.startswith("o") and len(w) >= 3 and rng.random() < rate:
                src = par_pref[int(rng.integers(0, len(par_pref)))]
                new_lws.append("o" + src[plen:])
            else:
                new_lws.append(w)
        out[p] = new_lws
    return out


def main():
    data = load_pages()
    print(f"Loaded {len(data['pages'])} pages with both labels and paragraphs; strata: { {k: len(v) for k, v in data['strata'].items()} }")

    rng = np.random.default_rng(1312026)

    # 1. PC-QO2O (30 seeds, 50% planted qo->o)
    pc_qo_vals = []
    pc_qo_sig = 0
    for s in range(30):
        planted = plant_respell(data, "qo", 0.50, rng)
        obs = eval_variant_pairs(data["pages"], planted, data["p_par"], use_types=True)
        nulls = run_nulls(data, planted, n_draws=300, seed=131100 + s, use_types=True)
        sc = score_against_nulls(obs, nulls)
        pc_qo_vals.append(obs["P_qo"])
        if sc["cross_page"]["P_qo"]["p_holm"] < 0.05 and sc["freq_len"]["P_qo"]["p_holm"] < 0.05:
            pc_qo_sig += 1
    pc_qo = {
        "n_seeds": 30, "plant_rate": 0.50,
        "mean_P_qo": round(float(np.mean(pc_qo_vals)), 4),
        "min_P_qo": round(float(np.min(pc_qo_vals)), 4),
        "power_both_nulls_holm": round(pc_qo_sig / 30.0, 4),
        "pass": bool(float(np.mean(pc_qo_vals)) >= 0.25 and pc_qo_sig / 30.0 >= 0.95),
    }
    print("PC-QO2O:", pc_qo)

    # 2. PC-CH2O (30 seeds, 50% planted ch->o)
    pc_ch_vals = []
    pc_ch_sig = 0
    for s in range(30):
        planted = plant_respell(data, "ch", 0.50, rng)
        obs = eval_variant_pairs(data["pages"], planted, data["p_par"], use_types=True)
        nulls = run_nulls(data, planted, n_draws=300, seed=131200 + s, use_types=True)
        sc = score_against_nulls(obs, nulls)
        pc_ch_vals.append(obs["P_qo_or_ch"])
        if sc["cross_page"]["P_qo_or_ch"]["p_holm"] < 0.05 and sc["freq_len"]["P_qo_or_ch"]["p_holm"] < 0.05:
            pc_ch_sig += 1
    pc_ch = {
        "n_seeds": 30, "plant_rate": 0.50,
        "mean_P_qo_or_ch": round(float(np.mean(pc_ch_vals)), 4),
        "min_P_qo_or_ch": round(float(np.min(pc_ch_vals)), 4),
        "power_both_nulls_holm": round(pc_ch_sig / 30.0, 4),
        "pass": bool(float(np.mean(pc_ch_vals)) >= 0.25 and pc_ch_sig / 30.0 >= 0.95),
    }
    print("PC-CH2O:", pc_ch)

    # 3. NC-SHUF-PAGES (200 seeds: within-stratum page permutation of labels)
    fpr_cp = collections.Counter()
    fpr_fl = collections.Counter()
    n_nc = 200
    for s in range(n_nc):
        shuf = shuffle_labels_within_stratum(data, rng)
        obs = eval_variant_pairs(data["pages"], shuf, data["p_par"], use_types=True)
        nulls = run_nulls(data, shuf, n_draws=250, seed=131300 + s, use_types=True)
        sc = score_against_nulls(obs, nulls)
        for k in ("P_qo", "P_qo_or_ch", "P_rev_qo"):
            if sc["cross_page"][k]["p"] < 0.05:
                fpr_cp[k] += 1
        if any(sc["cross_page"][k]["p_holm"] < 0.05 for k in ("P_qo", "P_qo_or_ch", "P_rev_qo")):
            fpr_cp["any_holm"] += 1
        for k in ("P_qo", "P_qo_or_ch"):
            if sc["freq_len"][k]["p"] < 0.05:
                fpr_fl[k] += 1
        if any(sc["freq_len"][k]["p_holm"] < 0.05 for k in ("P_qo", "P_qo_or_ch")):
            fpr_fl["any_holm"] += 1
    nc_shuf = {
        "n_seeds": n_nc,
        "fpr_cross_page": {k: round(v / n_nc, 4) for k, v in fpr_cp.items()},
        "fpr_freq_len": {k: round(v / n_nc, 4) for k, v in fpr_fl.items()},
        "pass": bool(fpr_cp["any_holm"] / n_nc <= 0.10 and fpr_fl["any_holm"] / n_nc <= 0.10),
    }
    print("NC-SHUF-PAGES:", nc_shuf)

    # 4. NC-PARA-SPLIT (200 seeds: within-page paragraph split — baseline natural same-page stem sharing)
    ps_qo, ps_qoch, ps_ex, ps_qonv, ps_qochnv = [], [], [], [], []
    for s in range(200):
        pseudo_lab = {}
        rem_par = {}
        for p in data["pages"]:
            lines = list(data["p_par_lines"][p].values())
            if len(lines) < 2:
                pseudo_lab[p] = []
                rem_par[p] = list(data["p_par"][p])
                continue
            perm = rng.permutation(len(lines))
            cut = max(1, len(lines) // 2)
            half_a = [w for idx in perm[:cut] for w in lines[int(idx)]]
            half_b = [w for idx in perm[cut:] for w in lines[int(idx)]]
            # Match o-word sample size to the page's label o-word count if possible
            o_a = [w for w in half_a if w.startswith("o") and len(w) >= 3]
            n_want = len([w for w in set(data["p_lab"][p]) if w.startswith("o") and len(w) >= 3])
            if len(o_a) > n_want and n_want > 0:
                idx_o = rng.choice(len(o_a), n_want, replace=False)
                pseudo_lab[p] = [o_a[int(i)] for i in idx_o]
            else:
                pseudo_lab[p] = o_a
            rem_par[p] = half_b
        obs = eval_variant_pairs(data["pages"], pseudo_lab, rem_par, use_types=True)
        ps_qo.append(obs["P_qo"])
        ps_qoch.append(obs["P_qo_or_ch"])
        ps_ex.append(obs["P_exact_share"])
        ps_qonv.append(obs["P_qo_excl_verbatim"])
        ps_qochnv.append(obs["P_qoch_excl_verbatim"])
    nc_para = {
        "n_seeds": 200,
        "P_qo_mean": round(float(np.mean(ps_qo)), 4),
        "P_qo_sd": round(float(np.std(ps_qo)), 4),
        "P_qo_or_ch_mean": round(float(np.mean(ps_qoch)), 4),
        "P_qo_or_ch_sd": round(float(np.std(ps_qoch)), 4),
        "P_exact_share_mean": round(float(np.mean(ps_ex)), 4),
        "P_qo_excl_verbatim_mean": round(float(np.mean(ps_qonv)), 4),
        "P_qoch_excl_verbatim_mean": round(float(np.mean(ps_qochnv)), 4),
        "pass": True,
    }
    print("NC-PARA-SPLIT (same-page paragraph baseline):", nc_para)

    all_pass = bool(pc_qo["pass"] and pc_ch["pass"] and nc_shuf["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "n_pages_with_both": len(data["pages"]),
        "PC_QO2O": pc_qo,
        "PC_CH2O": pc_ch,
        "NC_SHUF_PAGES": nc_shuf,
        "NC_PARA_SPLIT": nc_para,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot131.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
