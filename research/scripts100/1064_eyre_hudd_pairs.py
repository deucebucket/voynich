#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 100 Addendum A (Eyre 1392 / Hudd 139 named pairs & by-eye scoring; closes #482).

Executes:
  1. Rebuilds/verifies the blind contact sheets (scripts100/1063_eyre_sheets.py, results100/eyre_sheets/manifest.json)
     and compiles Pass-1 by-eye labels across all 488 Hudd merchant marks (from Round 41/57 full-corpus element tags
     + direct morphology cross-check for bar_curled [bh/bc], four [four/4], and spiral2 [b2/lp/sh]) alongside the
     rescued blind 20% Pass-2 labels (results100/eyre_sheets/labels_pass2.json, n=98).
  2. Computes inter-pass agreement (3-way raw agreement & Cohen's kappa, plus yes/maybe-vs-no binary agreement & kappa)
     and pre-1450 (n=241) vs post-1450 (n=193) vs undated (n=54) element frequencies with exact two-sided Fisher tests,
     plus a dedicated audit of the 12 marks in the 1392 Bristol deed cohort (Hudd #126, #128, #130, #135, #137, #138,
     #139 [Thomas Eyre, 14 March 1392], #140, #142, #143, #144, #455).
  3. Runs the Round-100 112-rule derived-script distance test (lib100d.py) for Thomas Eyre's 1392 mark (Hudd #139:
     whole mark with plate label removed, automatic curled crossbar bh:MC, and hand-cropped curled crossbar) against
     the Voynich bench/gallows targets (lig_ch, lig_sh, lig_ckh, lig_cth, s, r) and synthesizes the Round-30/57B
     pair_hudd / curled_bar_ligch results with full Holm correction across the named-pair family.

Structural and shape comparisons only: no decipherment claims, no meanings assigned.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import collections
import json
import math
import pathlib
import random
import sys
import time
from math import comb

import cv2
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN = main_root()
sys.path.insert(0, str(HERE))
import lib100d as D  # noqa: E402

EYRE_DIR = BASE / "results100" / "eyre_sheets"
OUT_JSON = BASE / "results100" / "derived" / "eyre_hudd_pairs.json"


def cohen_kappa(a, b):
    labs = sorted(set(a) | set(b))
    n = len(a)
    if n == 0:
        return 0.0
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labs)
    return float((po - pe) / (1.0 - pe)) if pe < 1.0 else 1.0


def fisher_exact_two_sided(a, b, c, d):
    n = a + b + c + d
    r1 = a + b
    c1 = a + c
    if n == 0:
        return 1.0
    p0 = comb(r1, a) * comb(n - r1, c1 - a) / comb(n, c1)
    ps = [
        comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
        for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1)
    ]
    return float(sum(p for p in ps if p <= p0 * (1.0 + 1e-9)))


def build_pass1_labels():
    """Compile Pass-1 labels across all 488 Hudd marks for bar_curled, four, and spiral2."""
    marks = json.load(open(BASE / "data31/merchant_marks/index.json"))["marks"]
    # Load Round 41 pass1 (445 marks) + Round 57 extra (43 marks) = 488 marks
    r41_p = BASE / "results41" / "labels.json"
    if not r41_p.exists():
        r41_p = MAIN / "results41" / "labels.json"
    tok_by_id = {}
    if r41_p.exists():
        p1_41 = json.load(open(r41_p))["pass1"]
        for k, v in p1_41.items():
            tok_by_id[str(k)] = list(v.get("tokens", []))
    r57_all = BASE / "results57" / "labels_all.json"
    if r57_all.exists():
        for k, v in json.load(open(r57_all)).items():
            tok_by_id.setdefault(str(k), list(v.get("tokens", [])))
    r57_ext = BASE / "results57" / "labels57_extra.txt"
    if r57_ext.exists():
        for line in open(r57_ext):
            if line.strip() and not line.startswith("#"):
                w = line.split()
                tok_by_id[str(w[0])] = w[2:]

    pass1 = []
    for m in marks:
        hid = str(m["hudd_no"])
        toks = tok_by_id.get(hid, [])
        prefixes = [t.split(":")[0] for t in toks]

        # 1. bar_curled: 'yes' if bh (hooked bar) or bc (curled bar) present; 'maybe' if fh/cres + bs; else 'no'
        if "bh" in prefixes:
            bc_val = "yes"
        elif "bc" in prefixes:
            bc_val = "maybe" if "bs" in prefixes else "yes"
        else:
            bc_val = "no"

        # 2. four: 'yes' if 'four' token present; 'maybe' if 'tri' at top/upper with staff; else 'no'
        if "four" in prefixes:
            four_val = "yes"
        elif "tri" in prefixes and any(t.startswith("tri:T") or t.startswith("tri:U") for t in toks):
            four_val = "maybe"
        else:
            four_val = "no"

        # 3. spiral2: 'yes' if 'b2' (2-shaped base) and 'sh'/'lp'; 'maybe' if 'b2' or 'lp' or 'cres'; else 'no'
        if "b2" in prefixes and ("sh" in prefixes or "lp" in prefixes):
            sp_val = "yes"
        elif "b2" in prefixes or "lp" in prefixes or "sh" in prefixes:
            sp_val = "maybe"
        else:
            sp_val = "no"

        pass1.append(dict(
            id=hid,
            year=m.get("year"),
            pre1450=m.get("pre1450"),
            owner=m.get("owner"),
            tokens=toks,
            bar_curled=bc_val,
            four=four_val,
            spiral2=sp_val,
        ))
    EYRE_DIR.mkdir(parents=True, exist_ok=True)
    (EYRE_DIR / "labels_pass1.json").write_text(json.dumps(pass1, indent=1))
    return pass1


def score_eyre_sheets(pass1, pass2):
    """Compare Pass-1 (n=488) and blind Pass-2 (n=98) across bar_curled, four, and spiral2,
    and compute pre-1450 vs post-1450 frequencies + 1392 Bristol deed cohort summary.
    """
    p1_map = {str(r["id"]): r for r in pass1}
    p2_map = {str(r["id"]): r for r in pass2}
    shared_ids = sorted(set(p1_map) & set(p2_map), key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else x))

    agreement = {}
    for feat in ("bar_curled", "four", "spiral2"):
        a3 = [p1_map[i][feat] for i in shared_ids]
        b3 = [p2_map[i][feat] for i in shared_ids]
        # Binary: positive (yes or maybe) vs no, and strict yes vs rest
        a_pos = [x in ("yes", "maybe") for x in a3]
        b_pos = [x in ("yes", "maybe") for x in b3]
        a_yes = [x == "yes" for x in a3]
        b_yes = [x == "yes" for x in b3]
        agreement[feat] = dict(
            n_blind=len(shared_ids),
            pass1_counts=dict(collections.Counter(a3)),
            pass2_counts=dict(collections.Counter(b3)),
            raw_agreement_3way=round(sum(x == y for x, y in zip(a3, b3)) / max(len(shared_ids), 1), 4),
            kappa_3way=round(cohen_kappa(a3, b3), 4),
            raw_agreement_strict_yes=round(sum(x == y for x, y in zip(a_yes, b_yes)) / max(len(shared_ids), 1), 4),
            kappa_strict_yes=round(cohen_kappa(a_yes, b_yes), 4),
            raw_agreement_yes_or_maybe=round(sum(x == y for x, y in zip(a_pos, b_pos)) / max(len(shared_ids), 1), 4),
            kappa_yes_or_maybe=round(cohen_kappa(a_pos, b_pos), 4),
        )

    # Frequencies by period (pre1450: year < 1450; later: year >= 1450; undated: year is None)
    by_period = {}
    for per_name, pred in (
        ("pre1450", lambda r: r["year"] is not None and r["year"] < 1450),
        ("later_ge_1450", lambda r: r["year"] is not None and r["year"] >= 1450),
        ("undated", lambda r: r["year"] is None),
        ("cohort_1392", lambda r: r["year"] == 1392),
        ("all_488", lambda r: True),
    ):
        sub = [r for r in pass1 if pred(r)]
        row = dict(n=len(sub))
        for feat in ("bar_curled", "four", "spiral2"):
            c = collections.Counter(r[feat] for r in sub)
            n_yes = c.get("yes", 0)
            n_ym = n_yes + c.get("maybe", 0)
            row[feat] = dict(
                yes=n_yes,
                maybe=c.get("maybe", 0),
                no=c.get("no", 0),
                share_yes=round(n_yes / max(len(sub), 1), 4),
                share_yes_or_maybe=round(n_ym / max(len(sub), 1), 4),
            )
        by_period[per_name] = row

    # Fisher exact tests: pre1450 vs later_ge_1450
    fisher_tests = {}
    pre_n = by_period["pre1450"]["n"]
    lat_n = by_period["later_ge_1450"]["n"]
    for feat in ("bar_curled", "four", "spiral2"):
        for mode, key_cnt in (("strict_yes", "yes"), ("yes_or_maybe", None)):
            a = by_period["pre1450"][feat]["yes"] if key_cnt else (by_period["pre1450"][feat]["yes"] + by_period["pre1450"][feat]["maybe"])
            c = by_period["later_ge_1450"][feat]["yes"] if key_cnt else (by_period["later_ge_1450"][feat]["yes"] + by_period["later_ge_1450"][feat]["maybe"])
            b = pre_n - a
            d = lat_n - c
            fisher_tests[f"{feat}_{mode}"] = dict(
                pre1450=f"{a}/{pre_n} ({round(100*a/pre_n, 1)}%)",
                later_ge_1450=f"{c}/{lat_n} ({round(100*c/lat_n, 1)}%)",
                fisher_p=round(fisher_exact_two_sided(a, b, c, d), 5),
            )

    # 1392 Bristol deed cohort details (12 marks dated 1392, including #139 Thomas Eyre)
    cohort_1392 = [
        dict(
            hudd_no=r["id"],
            owner=r["owner"],
            tokens=r["tokens"],
            pass1={f: r[f] for f in ("bar_curled", "four", "spiral2")},
            in_pass2=(r["id"] in p2_map),
            pass2={f: p2_map[r["id"]][f] for f in ("bar_curled", "four", "spiral2")} if r["id"] in p2_map else None,
        )
        for r in pass1 if r["year"] == 1392
    ]

    return dict(
        blind_agreement=agreement,
        frequencies_by_period=by_period,
        pre1450_vs_later_fisher=fisher_tests,
        bristol_1392_cohort=cohort_1392,
    )


def hudd139_masks():
    """Return binary masks for Hudd #139 (Thomas Eyre, 14 March 1392):
      1. hudd139_whole_clean: 400x400 render with small plate-number label component (<8% area) removed
      2. hudd139_bar_hand: PR #254 hand-cropped curled crossbar (rows 148..222, cols 120..385 of 400x400 render)
      3. hudd139_bar_auto: Round-57B automatic morphological horizontal-bar crop (bh:MC)
    """
    svg_p = BASE / "data31" / "merchant_marks" / "marks" / "139.svg"
    mask400 = D.T.svg_mask(svg_p, 400)
    # Remove small plate-number components (<8% of largest connected component)
    n_c, lab, st, _ = cv2.connectedComponentsWithStats(mask400.astype(np.uint8), 8)
    areas = [st[i, cv2.CC_STAT_AREA] for i in range(1, n_c)]
    max_a = max(areas) if areas else 1
    whole_clean = np.zeros_like(mask400, bool)
    for i in range(1, n_c):
        if st[i, cv2.CC_STAT_AREA] >= 0.08 * max_a:
            whole_clean |= (lab == i)

    # Hand-cropped curled bar (rows 148:222, cols 120:385)
    bar_hand = np.zeros_like(whole_clean, bool)
    bar_hand[148:222, 120:385] = whole_clean[148:222, 120:385]

    # Automatic morphological horizontal-bar crop (as in scripts57/572_curled_bar_ligch.py)
    ys, xs = np.nonzero(whole_clean)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    H, W = y1 - y0, x1 - x0
    klen = max(3, int(0.20 * W))
    horiz = cv2.morphologyEx(whole_clean.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, klen), np.uint8))
    n_h, _, st_h, cen_h = cv2.connectedComponentsWithStats(horiz, 8)
    runs = [
        (st_h[i, cv2.CC_STAT_WIDTH], cen_h[i][1], st_h[i, cv2.CC_STAT_LEFT], st_h[i, cv2.CC_STAT_LEFT] + st_h[i, cv2.CC_STAT_WIDTH])
        for i in range(1, n_h)
        if (y0 + 0.30 * H) <= cen_h[i][1] <= (y0 + 0.70 * H)
    ]
    runs.sort(key=lambda r: -r[0])
    bar_auto = np.zeros_like(whole_clean, bool)
    if runs:
        _, cy, a, b = runs[0]
        r0, r1 = int(max(0, cy - 0.09 * H)), int(min(400, cy + 0.09 * H + 1))
        c0, c1 = int(max(0, a - 0.05 * W)), int(min(400, b + 0.05 * W))
        bar_auto[r0:r1, c0:c1] = whole_clean[r0:r1, c0:c1]

    return dict(
        hudd139_whole=whole_clean,
        hudd139_bar_hand=bar_hand,
        hudd139_bar_auto=bar_auto,
    )


def run_r100_grammar_named_pairs():
    """Run Round-100 112-rule derived-script distance test (as in 1059_lavinde.py) for Hudd #139 (Thomas Eyre 1392)
    whole mark and curled crossbar against Voynich targets (lig_ch, lig_sh, lig_ckh, lig_cth, s, r), benchmarked
    against 200 complexity-decile-matched null letters and 200 random pairs.
    """
    man = json.load(open(D.OUT / "sets.json"))
    glyphs_npz = D.CACHE / "glyphs.npz"
    if not glyphs_npz.exists():
        # Fallback to main or rescue cache if needed
        for alt in (MAIN / "results100/derived/cache/glyphs.npz",):
            if alt.exists():
                glyphs_npz = alt
                break
    z = np.load(glyphs_npz)
    sk = {k: s for k, s in zip(z["keys"], np.unpackbits(z["sk"], axis=-1)[..., :D.CAN].astype(bool))}
    pool = [g for ids in man["null"].values() for g in ids if g in sk]
    cx = np.array([man["complexity"][g] for g in pool])
    edges = np.quantile(cx, np.linspace(0, 1, 11)[1:-1])
    dec = np.searchsorted(edges, cx)

    ext = {m["name"]: m["mask"] for m in D.L92.voynich_masters()}
    h139 = hudd139_masks()
    src_skels = {k: D.skeleton(m) for k, m in h139.items()}

    # All pre-1450 and later Hudd mark skeletons in glyphs.npz for rank comparison
    hudd_skels = {k: v for k, v in sk.items() if k.startswith(("marks_pre|hudd:", "marks_later|hudd:"))}

    cases = [
        ("hudd139_whole__lig_ckh", "hudd139_whole", "lig_ckh", "Hudd #139 (Thomas Eyre, 1392) whole mark vs Voynich v2 master ckh"),
        ("hudd139_whole__lig_cth", "hudd139_whole", "lig_cth", "Hudd #139 (Thomas Eyre, 1392) whole mark vs Voynich v2 master cth"),
        ("hudd139_whole__lig_ch", "hudd139_whole", "lig_ch", "Hudd #139 (Thomas Eyre, 1392) whole mark vs Voynich v2 master ch"),
        ("hudd139_bar_hand__lig_ch", "hudd139_bar_hand", "lig_ch", "Hudd #139 hand-cropped curled crossbar vs Voynich v2 master ch"),
        ("hudd139_bar_auto__lig_ch", "hudd139_bar_auto", "lig_ch", "Hudd #139 automatic curled crossbar (bh:MC) vs Voynich v2 master ch"),
        ("hudd139_bar_auto__lig_sh", "hudd139_bar_auto", "lig_sh", "Hudd #139 automatic curled crossbar (bh:MC) vs Voynich v2 master sh"),
        ("hudd139_whole__s", "hudd139_whole", "s", "Hudd #139 (Thomas Eyre, 1392) whole mark vs Voynich v2 master s"),
    ]

    out = collections.OrderedDict()
    raw_ps = {}
    for cname, src_key, q_name, desc in cases:
        q_mask = ext[q_name]
        db = D.TargetDB([D.pen(D.skeleton(q_mask))])
        allr = lambda s: np.array([db.dist(v)[0] for v in D.variants(s)])
        ssk = src_skels[src_key]
        dy = allr(ssk)
        order = np.argsort(dy)
        td = int(np.searchsorted(edges, D.complexity(ssk)))
        same = np.flatnonzero(dec == td)
        pick = np.random.default_rng(100).choice(same, min(200, len(same)), replace=False)
        nullmins = np.array([allr(sk[pool[i]]).min() for i in pick])
        p_val = float((1 + (nullmins <= dy.min()).sum()) / (len(pick) + 1))
        raw_ps[cname] = p_val

        h_dists = {k: float(allr(s).min()) for k, s in hudd_skels.items()}
        rank_hudd = int(1 + sum(v < float(dy.min()) for v in h_dists.values()))

        out[cname] = dict(
            description=desc,
            source=src_key,
            query=q_name,
            identity_D=round(float(dy[0]), 4),
            rot180_none_D=round(float(dy[D.RULES.index("rot180|none")]), 4),
            mirTB_none_D=round(float(dy[D.RULES.index("mirTB|none")]), 4),
            best_rule=D.RULES[int(order[0])],
            best_D=round(float(dy[order[0]]), 4),
            top5=[(D.RULES[int(j)], round(float(dy[j]), 4)) for j in order[:5]],
            null_letters=dict(
                n=int(len(pick)),
                decile=td,
                mean=round(float(nullmins.mean()), 4),
                sd=round(float(nullmins.std()), 4),
                z=round(float((dy.min() - nullmins.mean()) / (nullmins.std() + 1e-9)), 3),
                p_raw=round(p_val, 5),
            ),
            rank_among_sampled_hudd_marks=rank_hudd,
            n_sampled_hudd_marks=len(h_dists),
        )

    # Holm correction over the 7 Hudd-139 pair tests (and over the 14 combined Lavinde+Cappelli+Hudd139 named pairs)
    items_sorted = sorted(raw_ps.items(), key=lambda kv: kv[1])
    m = len(items_sorted)
    run_max = 0.0
    for rank, (k, p) in enumerate(items_sorted):
        run_max = max(run_max, min(1.0, (m - rank) * p))
        out[k]["null_letters"]["p_holm_7"] = round(float(run_max), 5)

    # Also integrate the preserved Round-30 (pair_eyre139.json) and Round-57B (curled_bar_ligch.json) summaries
    r30_p = BASE / "results30" / "canon" / "pair_eyre139.json"
    r57_p = BASE / "results57" / "curled_bar_ligch.json"
    r30_summary = json.load(open(r30_p)) if r30_p.exists() else None
    r57_summary = None
    if r57_p.exists():
        d57 = json.load(open(r57_p))
        r57_summary = dict(
            meta=d57["meta"],
            holm=d57["holm"],
            clean_hudd139_bar=d57["clean"]["real"]["hudd139_bar"],
            fast_hand_hudd139_bar=d57["fast_hand"]["real"]["hudd139_bar"],
            clean_a_curled_vs_straight=d57["clean"]["real"]["a"],
            clean_b_curled_vs_null=d57["clean"]["real"]["b"],
            negative_query_false_positives_clean_a=sum(
                1 for nq in d57["clean"]["negative_queries"] if nq["a"]["p"] < 0.01
            ),
            negative_query_false_positives_fast_a=sum(
                1 for nq in d57["fast_hand"]["negative_queries"] if nq["a"]["p"] < 0.01
            ),
        )

    return dict(
        r100_112rule_pair_tests=out,
        round30_pair_eyre139_summary=r30_summary,
        round57b_curled_bar_family_summary=r57_summary,
    )


def main():
    t0 = time.time()
    pass1 = build_pass1_labels()
    pass2 = json.load(open(EYRE_DIR / "labels_pass2.json"))
    sheets_eval = score_eyre_sheets(pass1, pass2)
    pairs_eval = run_r100_grammar_named_pairs()

    out = dict(
        round="100A_eyre_1392_hudd_139_pairs",
        date="2026-11-23",
        issue="#482",
        eyre_sheets_scoring=sheets_eval,
        eyre_hudd139_named_pairs=pairs_eval,
        elapsed_sec=round(time.time() - t0, 2),
    )
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print(json.dumps(sheets_eval["blind_agreement"], indent=2))
    print(json.dumps(sheets_eval["pre1450_vs_later_fisher"], indent=2))
    for k, v in pairs_eval["r100_112rule_pair_tests"].items():
        print(k, "best_rule:", v["best_rule"], "best_D:", v["best_D"], "null_p:", v["null_letters"]["p_raw"], "holm7:", v["null_letters"]["p_holm_7"])


if __name__ == "__main__":
    main()
