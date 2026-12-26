#!/usr/bin/env python3
"""Round 93 step 3 (PREREG93 section 'Step 3'): opener outcomes O1-O5 vs predictors P1-P8 within form,
with page-unit / within-page / within-bifolium nulls (1,999), Holm over the tests whose labels pass the
reliability gate; planted-link positive control (200 sims); text negative controls on the 10b skeleton;
null-label control (labels permuted within page, 30 seeds).
-> results93/tests.json, results93/controls.json"""
import sys, collections
import numpy as np
import common93 as C
import lib93 as T

N_PERM, N_SIM, SIM_PERM = (99, 4, 19) if C.FAST else (1999, 200, 199)
OUTS = ["O1", "O2", "O3", "O4", "O5"]
GATE_OF = {"O1": ["R"], "O2": ["R", "RL"], "O3": ["LE"], "O4": ["AT"], "O5": ["R", "RE"]}
PREDS = {  # code: (field, kind, null)
    "P1": ("section", "cat", "page_label"), "P2": ("hand", "cat", "page_label"),
    "P3": ("n_lines", "num", "within_page"), "P4": ("n_words", "num", "within_page"),
    "P5": ("first_on_page", "num", "within_page"), "P6": ("stripped", "word", "within_bifolium"),
    "P7": ("line2_gallows", "num", "within_page"), "P8a": ("first_word_len", "num", "within_page"),
    "P8b": ("first_line_words", "num", "within_page"),
}


def build(rows):
    for r in rows:
        r["first_on_page"] = float(r["par_on_page"] == 0)
        r["line2_gallows"] = float(bool(r["line2_gallows"]))
        r.update(T.outcomes(r))
    return rows


def stat_and_null(sub, o, p, n_perm, rng, y_override=None):
    field, kind, null = PREDS[p]
    y = np.array([r[o] for r in sub], float) if y_override is None else y_override
    form = [r["form"] for r in sub]
    if kind == "cat":
        x = np.array([str(r[field]) for r in sub])
        obs = T.cramer_sum(y, x, form)
        pages = sorted(set(r["page"] for r in sub))
        lab = {pg: str(next(r[field] for r in sub if r["page"] == pg)) for pg in pages}
        pg_arr = [r["page"] for r in sub]
        nul = []
        for _ in range(n_perm):
            sh = rng.permutation([lab[pg] for pg in pages])
            m = dict(zip(pages, sh))
            nul.append(T.cramer_sum(y, np.array([m[q] for q in pg_arr]), form))
        return obs, np.array(nul), False
    if kind == "word":
        words = [r[field] for r in sub]
        numeric = o == "O2"
        obs, npairs = T.same_word_agreement(y, words, form, numeric)
        groups = [f"{r['bifolium']}|{r['form']}" for r in sub]
        P = T.perm_within(n_perm, groups, rng)
        nul = np.array([T.same_word_agreement(y[pp], words, form, numeric)[0] for pp in P])
        return obs, nul, False
    x = np.array([r[field] for r in sub], float)
    groups = [f"{r['page']}|{r['form']}" for r in sub]
    obs = T.corr_within(y, x, groups)
    P = T.perm_within(n_perm, groups, rng)
    nul = np.array([T.corr_within(y[pp], x, groups) for pp in P])
    return obs, nul, True


def subset(rows, o, p):
    sub = [r for r in rows if r[o] is not None]
    if PREDS[p][2] == "within_page":
        c = collections.Counter((r["page"], r["form"]) for r in sub)
        sub = [r for r in sub if c[(r["page"], r["form"])] >= 2]
    return sub


def run_family(rows, tests, n_perm, seed):
    res = {}
    for o, p in tests:
        sub = subset(rows, o, p)
        if len(sub) < 8:
            res[f"{o}x{p}"] = dict(n=len(sub), skipped="too few rows")
            continue
        rng = np.random.default_rng(C.seed_of(seed, o, p))
        obs, nul, two = stat_and_null(sub, o, p, n_perm, rng)
        res[f"{o}x{p}"] = dict(n=len(sub), **T.summarize(obs, nul, two_sided=two))
    keys = [k for k in res if "p" in res[k]]
    rej, adj = C.holm([res[k]["p"] for k in keys])
    for k, a, r in zip(keys, adj, rej):
        res[k]["p_holm"] = a
        res[k]["holm_sig"] = bool(r)
    return res


# ---------------------------------------------------------------- planted-link positive control
def plant(sub, o, p, rng):
    field, kind, _ = PREDS[p]
    n = len(sub)
    y = np.array([r[o] for r in sub], float)
    binary = o != "O2"
    forms = np.array([r["form"] for r in sub])
    if kind == "word":
        words = [r[field] for r in sub]
        c = collections.Counter(words)
        rep = [w for w in c if c[w] >= 2]
        chosen = set(rng.choice(rep, size=max(1, len(rep) // 4), replace=False)) if rep else set()
        y = y.copy()
        for i, w in enumerate(words):
            if w in chosen:
                y[i] = 1.0 if binary else np.quantile(y, 0.9)
        return y
    if kind == "cat":
        x = np.array([str(r[field]) for r in sub])
        cats = sorted(set(x))
        hi = set(rng.choice(cats, size=max(1, len(cats) // 2), replace=False))
        s = np.array([1.0 if v in hi else 0.0 for v in x])
    else:
        s = np.array([r[field] for r in sub], float)
        s = (s - s.mean()) / (s.std() or 1)
    if binary:
        # odds ratio 3 per unit of the (standardised or 0/1) predictor, base rate kept per form
        out = np.zeros(n)
        for f in np.unique(forms):
            m = forms == f
            base = np.clip(y[m].mean(), 0.05, 0.95)
            lo = np.log(base / (1 - base)) + np.log(3) * (s[m] - s[m].mean())
            out[m] = rng.random(m.sum()) < 1 / (1 + np.exp(-lo))
        return out
    # numeric outcome: Spearman about 0.30 within form, marginal of y kept by rank mapping
    out = np.zeros(n)
    for f in np.unique(forms):
        m = np.where(forms == f)[0]
        z = 0.31 * s[m] + np.sqrt(1 - 0.31 ** 2) * rng.standard_normal(len(m))
        out[m[np.argsort(z)]] = np.sort(y[m])
    return out


def power(rows, tests, m_family):
    res = {}
    for o, p in tests:
        sub = subset(rows, o, p)
        if len(sub) < 8:
            continue
        rng = np.random.default_rng(C.seed_of("plant", o, p))
        hits = 0
        for s in range(N_SIM):
            y = plant(sub, o, p, rng)
            obs, nul, two = stat_and_null(sub, o, p, SIM_PERM, rng, y_override=y)
            hits += T.p_normal(obs, nul, two) < 0.05 / m_family
        res[f"{o}x{p}"] = dict(n=len(sub), detected=hits / N_SIM, powered=hits / N_SIM >= 0.8)
        print("power", o, p, hits / N_SIM, flush=True)
    return res


# ---------------------------------------------------------------- text negative controls
def control_predictors(rows, name):
    """recompute text-derived predictors (P6, P7, P8a) from a control corpus laid on the 10b skeleton"""
    sys.path.insert(0, str(C.BASE / "scripts37"))
    import sim37
    L = C.L
    if name == "shuffled_voynich":
        toks = L.shuffle_tokens(L.load_corpus("voynich_running", version="10b"), "within_page", 93002)
    elif name == "timm":
        toks = sim37.f3_timm(93001)
    else:
        src = {"latin": "latin_bede", "italian": "italian_dante", "subst_latin": "latin_bede"}[name]
        ft = L.load_full_text(src)
        words = [list(w) for line in ft for w in line["w"]][:len(sim37.skeleton())]
        toks = sim37.lay(words)
        if name == "subst_latin":
            toks = L.substitution_encrypt(toks, seed=1)[0]
    pars = collections.OrderedDict()
    for t in toks:
        pars.setdefault(t["par"], []).append(t)
    for ts in pars.values():
        for t in ts:
            t["u"] = C.split_units(t["u"])
    first_units = collections.Counter(ts[0]["u"][0] for ts in pars.values() if ts[0]["u"])
    top4 = {u for u, _ in first_units.most_common(4)}
    info = {}
    for pid, ts in pars.items():
        lines = list(collections.OrderedDict.fromkeys(t["ln"] for t in ts))
        second = [t for t in ts if len(lines) > 1 and t["ln"] == lines[1]]
        u = ts[0]["u"]
        info[pid] = dict(stripped="".join(u[1:]), line2_gallows=float(bool(second) and second[0]["u"][0] in top4),
                         first_word_len=len(u))
    out = []
    for r in rows:
        r = dict(r)
        r.update(info[r["par"]])
        out.append(r)
    return out


def main():
    cat = C.load("catalogue.json")["rows"]
    kap = C.load("kappa.json")["labels"]
    rows = build(T.analysis_rows(cat))
    gate = {lab: bool(v.get("gate")) for lab, v in kap.items()}
    tests, gated_out = [], []
    for o in OUTS:
        ok = all(gate.get(l, False) for l in GATE_OF[o])
        for p in PREDS:
            (tests if ok else gated_out).append((o, p))
    print("rows", len(rows), "tests", len(tests), "gated out", len(gated_out), flush=True)
    real = run_family(rows, tests, N_PERM, "real")
    # descriptive (no test) for gated-out outcomes
    desc = run_family(rows, gated_out, N_PERM, "real_gated") if gated_out else {}
    pw = power(rows, tests, max(1, len(tests)))
    for k in real:
        if k in pw:
            real[k]["planted_detected"] = pw[k]["detected"]
            real[k]["powered"] = pw[k]["powered"]
    forms = collections.Counter(r["form"] for r in rows)
    C.dump(C.RES / "tests.json", dict(n_rows=len(rows), forms=forms, n_tests=len(tests), tests=real,
                                      gated_out_descriptive=desc, gate=gate))
    # negative controls
    text_preds = ["P6", "P7", "P8a"]
    ctrl = {}
    for name in ["latin", "italian", "subst_latin", "timm", "shuffled_voynich"]:
        crow = build(control_predictors(rows, name))
        ctrl[name] = run_family(crow, [(o, p) for o, p in tests if p in text_preds], N_PERM, "ctrl_" + name)
        print("control", name, sum(v.get("holm_sig", False) for v in ctrl[name].values()), flush=True)
    # null-label control: labels permuted within page, 30 seeds, 199 perms each
    nl = []
    for s in range(3 if C.FAST else 30):
        rng = np.random.default_rng(9300 + s)
        shuf = [dict(r) for r in rows]
        bypage = collections.defaultdict(list)
        for i, r in enumerate(shuf):
            bypage[r["page"]].append(i)
        for ii in bypage.values():
            perm = rng.permutation(ii)
            labs = [rows[j]["lab"] for j in perm]
            for i, lab in zip(ii, labs):
                shuf[i]["lab"] = lab
        shuf = build(T.analysis_rows(shuf))
        rr = run_family(shuf, tests, 199, f"nl{s}")
        nl.append(sum(v.get("holm_sig", False) for v in rr.values()))
    C.dump(C.RES / "controls.json", dict(
        note="P3, P4, P5, P8b are skeleton properties and are identical on every laid control; only text-derived "
             "predictors (P6, P7, P8a) are recomputed. Null-label control: Holm-significant tests per seed.",
        text_controls=ctrl, null_label_holm_sig_per_seed=nl, planted=pw))
    print("null-label seeds with any Holm hit:", sum(1 for x in nl if x))


if __name__ == "__main__":
    main()
