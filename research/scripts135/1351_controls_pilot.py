#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 135 Step 1: Blind Controls Pilot for Gallows Substitutability (#169).

Pilots:
  1) PC-LATIN-DECORATED: Bede Latin with 80% line-1 c->C*, p->P* planted decorated capitals
  2) PC-VOY-DECORATED: 30 seeds on Voynich body lines (excluding real p/f) with 80% planted t->p_syn, k->f_syn
  3) NC-UNDIFFERENTIATED: 200 seeds pooling t/k into random p_null/f_null (80:20) -> Delta_diag FPR <= 0.10
Does NOT inspect real Voynich p/f words.
Writes results135/controls_pilot135.json.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import collections
import json
import math
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results135"
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def frame_counter(words, unit, pos_mode="initial"):
    """Extract (left, right) frame counts for `unit` in `words`.
    pos_mode:
      - 'initial': unit at start of word (left == '')
      - 'all': first occurrence of unit anywhere in word (excluding bench c<g>h when unit in 'ktfp')
      - 'bench': unit in ('cph','cfh','cth','ckh','ch','sh') anywhere in word
    """
    c = collections.Counter()
    ulen = len(unit)
    for w in words:
        if pos_mode == "initial":
            if w.startswith(unit) and len(w) > ulen:
                c[("", w[ulen:])] += 1
        elif pos_mode == "bench":
            idx = w.find(unit)
            if idx != -1:
                c[(w[:idx], w[idx + ulen:])] += 1
        else:
            # Standalone single gallows (skip bench c<g>h)
            for idx in range(len(w)):
                if w[idx:idx + ulen] == unit:
                    if unit in ("k", "t", "f", "p") and idx > 0 and idx + 1 < len(w) and w[idx - 1] == "c" and w[idx + 1] == "h":
                        continue
                    c[(w[:idx], w[idx + ulen:])] += 1
                    break
    return c


def cos_sim(c1, c2, log_weight=False):
    if not c1 or not c2:
        return 0.0
    keys = set(c1) & set(c2)
    if not keys:
        return 0.0
    f = (lambda x: math.log1p(x)) if log_weight else (lambda x: float(x))
    dot = sum(f(c1[k]) * f(c2[k]) for k in keys)
    n1 = math.sqrt(sum(f(v) ** 2 for v in c1.values()))
    n2 = math.sqrt(sum(f(v) ** 2 for v in c2.values()))
    return dot / max(1e-12, n1 * n2)


def js_sim(c1, c2):
    """1 - Jensen-Shannon divergence (base 2, in [0, 1])."""
    t1 = sum(c1.values())
    t2 = sum(c2.values())
    if t1 == 0 or t2 == 0:
        return 0.0
    keys = set(c1) | set(c2)
    jsd = 0.0
    for k in keys:
        p = c1.get(k, 0) / t1
        q = c2.get(k, 0) / t2
        m = 0.5 * (p + q)
        if p > 0:
            jsd += 0.5 * p * math.log2(p / m)
        if q > 0:
            jsd += 0.5 * q * math.log2(q / m)
    return max(0.0, 1.0 - jsd)


def diag_perm_test(frames_p, frames_f, c_t, c_k, n_perm=1000, seed=13501):
    """Exact permutation test of diagonal specificity Delta_diag = [sim(p,t)+sim(f,k)] - [sim(p,k)+sim(f,t)]
    by randomly reassigning the labels (p, f) across the pooled first-line token frame list."""
    rng = np.random.default_rng(seed)
    c_p = collections.Counter(frames_p)
    c_f = collections.Counter(frames_f)
    np_ = len(frames_p)
    pool = frames_p + frames_f
    n_tot = len(pool)

    def calc(cp, cf):
        d_cos = (cos_sim(cp, c_t, False) + cos_sim(cf, c_k, False)) - (cos_sim(cp, c_k, False) + cos_sim(cf, c_t, False))
        d_lcos = (cos_sim(cp, c_t, True) + cos_sim(cf, c_k, True)) - (cos_sim(cp, c_k, True) + cos_sim(cf, c_t, True))
        d_js = (js_sim(cp, c_t) + js_sim(cf, c_k)) - (js_sim(cp, c_k) + js_sim(cf, c_t))
        return d_cos, d_lcos, d_js

    obs = calc(c_p, c_f)
    if np_ == 0 or len(frames_f) == 0:
        return {"obs": obs, "p_cos": 1.0, "p_lcos": 1.0, "p_js": 1.0}

    n_cos = np.empty(n_perm)
    n_lcos = np.empty(n_perm)
    n_js = np.empty(n_perm)
    for i in range(n_perm):
        perm = rng.permutation(n_tot)
        cp = collections.Counter(pool[int(j)] for j in perm[:np_])
        cf = collections.Counter(pool[int(j)] for j in perm[np_:])
        n_cos[i], n_lcos[i], n_js[i] = calc(cp, cf)

    return {
        "cos": {"obs": round(obs[0], 4), "null_sd": round(float(n_cos.std()), 4),
                "z": round(float((obs[0] - n_cos.mean()) / (n_cos.std() + 1e-12)), 2),
                "p": round(float((1 + np.sum(n_cos >= obs[0] - 1e-12)) / (n_perm + 1)), 5)},
        "log_cos": {"obs": round(obs[1], 4), "null_sd": round(float(n_lcos.std()), 4),
                    "z": round(float((obs[1] - n_lcos.mean()) / (n_lcos.std() + 1e-12)), 2),
                    "p": round(float((1 + np.sum(n_lcos >= obs[1] - 1e-12)) / (n_perm + 1)), 5)},
        "js_sim": {"obs": round(obs[2], 4), "null_sd": round(float(n_js.std()), 4),
                   "z": round(float((obs[2] - n_js.mean()) / (n_js.std() + 1e-12)), 2),
                   "p": round(float((1 + np.sum(n_js >= obs[2] - 1e-12)) / (n_perm + 1)), 5)},
    }


def load_voynich_para_lines():
    """Return list of (page_id, section, currier, hand, lip, words) for paragraph loci."""
    by_line = collections.OrderedDict()
    meta = {}
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            lt = r.get("locus_type") or ""
            if len(lt) >= 2 and lt[1] == "P":
                lid = r["line_id"]
                by_line.setdefault(lid, []).append(r["word"])
                meta[lid] = (r["page_id"], str(r["section"]), str(r["currier_language"]), str(r["hand"]), int(r.get("line_in_paragraph") or 1))
    return [(lid, *meta[lid], ws) for lid, ws in by_line.items()]


def main():
    rng = np.random.default_rng(1352026)

    # ---- 1. PC-LATIN-DECORATED (Bede Latin from data10/corpora10b.json)
    c10_path = MAIN_REPO / "data10" / "corpora10b.json"
    c10 = json.load(open(c10_path))
    corps = c10["corpora"]
    bede_key = next(k for k in corps if "bede" in k.lower())
    bede_obj = corps[bede_key]
    bede_list = bede_obj["tokens"] if isinstance(bede_obj, dict) else bede_obj
    bede_toks = [t["w"] if isinstance(t, dict) else str(t) for t in bede_list]
    # Segment into 8-word lines, every 5th line = paragraph first line (20%)
    l1_lat, body_lat = [], []
    for li in range(0, len(bede_toks), 8):
        chunk = bede_toks[li:li + 8]
        if (li // 8) % 5 == 0:
            for w in chunk:
                if w.startswith("c") and len(w) > 1 and rng.random() < 0.80:
                    l1_lat.append("C" + w[1:])
                elif w.startswith("p") and len(w) > 1 and rng.random() < 0.80:
                    l1_lat.append("P" + w[1:])
                else:
                    l1_lat.append(w)
        else:
            body_lat.extend(chunk)
    cands_lat = ["c", "p", "s", "d", "t", "m", "a", "e", "i", "q", "v", "r", "n", "l"]
    c_C = frame_counter(l1_lat, "C", "initial")
    c_P = frame_counter(l1_lat, "P", "initial")
    body_cands_lat = {x: frame_counter(body_lat, x, "initial") for x in cands_lat}
    rank_C = sorted(cands_lat, key=lambda x: -cos_sim(c_C, body_cands_lat[x], True))
    rank_P = sorted(cands_lat, key=lambda x: -cos_sim(c_P, body_cands_lat[x], True))
    fp_C = [("", w[1:]) for w in l1_lat if w.startswith("C") and len(w) > 1]
    fp_P = [("", w[1:]) for w in l1_lat if w.startswith("P") and len(w) > 1]
    diag_lat = diag_perm_test(fp_C, fp_P, body_cands_lat["c"], body_cands_lat["p"], n_perm=500, seed=13501)
    pc_latin = {
        "n_C": len(fp_C), "n_P": len(fp_P),
        "top3_for_C": [(x, round(cos_sim(c_C, body_cands_lat[x], True), 4), round(js_sim(c_C, body_cands_lat[x]), 4)) for x in rank_C[:3]],
        "top3_for_P": [(x, round(cos_sim(c_P, body_cands_lat[x], True), 4), round(js_sim(c_P, body_cands_lat[x]), 4)) for x in rank_P[:3]],
        "diag": diag_lat,
        "pass": bool(rank_C[0] == "c" and rank_P[0] == "p" and diag_lat["log_cos"]["p"] < 0.005 and diag_lat["js_sim"]["p"] < 0.005),
    }
    print("PC-LATIN-DECORATED:", pc_latin)

    # ---- 2. PC-VOY-DECORATED (30 seeds on Voynich body lines ONLY, pos_mode='all' — blind to real p/f!)
    lines = load_voynich_para_lines()
    body_lines = [ws for (_, _, _, _, _, lip, ws) in lines if lip > 1]
    cands_voy = ["t", "k", "qo", "qot", "qok", "o", "ot", "ok", "ch", "sh", "d", "s", "l", "r"]

    r1_t_ok = r1_k_ok = diag_sig = 0
    for s in range(30):
        perm = rng.permutation(len(body_lines))
        cut = len(body_lines) // 5
        syn_l1_raw = [w for idx in perm[:cut] for w in body_lines[int(idx)] if "p" not in w and "f" not in w]
        syn_body = [w for idx in perm[cut:] for w in body_lines[int(idx)] if "p" not in w and "f" not in w]
        cp_raw = frame_counter(syn_l1_raw, "t", "all")
        cf_raw = frame_counter(syn_l1_raw, "k", "all")
        fp_p = [k for k, cnt in cp_raw.items() for _ in range(cnt) if rng.random() < 0.80]
        fp_f = [k for k, cnt in cf_raw.items() for _ in range(cnt) if rng.random() < 0.80]
        cp = collections.Counter(fp_p)
        cf = collections.Counter(fp_f)
        bc = {x: frame_counter(syn_body, x, "all") for x in cands_voy}
        top_p = max(cands_voy, key=lambda x: js_sim(cp, bc[x]))
        top_f = max(cands_voy, key=lambda x: js_sim(cf, bc[x]))
        if top_p == "t":
            r1_t_ok += 1
        if top_f == "k":
            r1_k_ok += 1
        dg = diag_perm_test(fp_p, fp_f, bc["t"], bc["k"], n_perm=300, seed=135100 + s)
        if dg["log_cos"]["p"] < 0.01 and dg["js_sim"]["p"] < 0.01:
            diag_sig += 1
    pc_voy = {
        "n_seeds": 30,
        "pos_mode": "all",
        "top1_p_to_t_rate": round(r1_t_ok / 30.0, 4),
        "top1_f_to_k_rate": round(r1_k_ok / 30.0, 4),
        "diag_power_p01": round(diag_sig / 30.0, 4),
        "pass": bool(r1_t_ok / 30.0 >= 0.95 and r1_k_ok / 30.0 >= 0.95 and diag_sig / 30.0 >= 0.95),
    }
    print("PC-VOY-DECORATED:", pc_voy)

    # ---- 3. NC-UNDIFFERENTIATED (200 seeds: pool t/k all-pos frames, randomly split 80:20 into p_null/f_null)
    all_body_words = [w for ws in body_lines for w in ws if "p" not in w and "f" not in w]
    bc_all = {x: frame_counter(all_body_words, x, "all") for x in ("t", "k")}
    ct_all = frame_counter(all_body_words, "t", "all")
    ck_all = frame_counter(all_body_words, "k", "all")
    tk_frames = [k for k, cnt in ct_all.items() for _ in range(cnt)] + [k for k, cnt in ck_all.items() for _ in range(cnt)]
    fpr_cos = fpr_lcos = fpr_js = 0
    n_nc = 200
    for s in range(n_nc):
        idxs = rng.choice(len(tk_frames), size=500, replace=False)
        sample = [tk_frames[int(i)] for i in idxs]
        fp_p = sample[:400]
        fp_f = sample[400:]
        dg = diag_perm_test(fp_p, fp_f, bc_all["t"], bc_all["k"], n_perm=200, seed=135500 + s)
        if dg["cos"]["p"] < 0.05:
            fpr_cos += 1
        if dg["log_cos"]["p"] < 0.05:
            fpr_lcos += 1
        if dg["js_sim"]["p"] < 0.05:
            fpr_js += 1
    nc_undiff = {
        "n_seeds": n_nc,
        "fpr_cos": round(fpr_cos / n_nc, 4),
        "fpr_log_cos": round(fpr_lcos / n_nc, 4),
        "fpr_js_sim": round(fpr_js / n_nc, 4),
        "pass": bool(fpr_cos / n_nc <= 0.10 and fpr_lcos / n_nc <= 0.10 and fpr_js / n_nc <= 0.10),
    }
    print("NC-UNDIFFERENTIATED:", nc_undiff)

    all_pass = bool(pc_latin["pass"] and pc_voy["pass"] and nc_undiff["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_LATIN_DECORATED": pc_latin,
        "PC_VOY_DECORATED": pc_voy,
        "NC_UNDIFFERENTIATED": nc_undiff,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot135.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
