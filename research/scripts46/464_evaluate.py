#!/usr/bin/env python3
"""Score the trained recognizers (run with the kraken venv python, CPU only).

    var/ocr-models/kraken/venv/bin/python scripts46/464_evaluate.py

O1 control CER; O2 Voynich held-out CER vs ZL and RF1b (+ N1 training nulls, N2 30-seed
evaluation null, Y = RF1b vs ZL); O3 confusion; O4 disagreement candidates (+ crops data for
465_sheet.py); O5 spaces (comma vs dot); O6 held-out transcription with per-unit confidence.
Writes results46/eval46.json, results46/confusion46.json, results46/disagreements46.json,
results46/spaces46.json, results46/heldout_transcription.json.
"""
import collections
import json
import os
import random
import sys

import numpy as np
import torch
from PIL import Image
from scipy import stats as SS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common46 as C
import crnn46 as N

torch.set_num_threads(int(os.environ.get("EVAL_THREADS", "4")))
N_BOOT = 2000
N_PERM = 30
META = {l["name"]: l for l in json.loads((C.RESULTS / "lines46.json").read_text())["lines"]}


def best_weights(run):
    w = C.VAR / "models_crnn" / run / "best.pt"
    if not w.exists():
        raise SystemExit(f"no best weights for {run}")
    return w


class Reader:
    def __init__(self, path, kind="voy"):
        self.model, alphabet = N.load(path)
        self.l2c = {i + 1: c for i, c in enumerate(alphabet)}
        self.space = alphabet.index(" ") + 1 if " " in alphabet else None
        self.kind = kind
        self.meta = META

    def read(self, f):
        nm = os.path.basename(str(f))[:-4]
        a, w = N.cached(nm, self.kind, self.meta.get(nm))
        with torch.no_grad():
            probs = self.model(torch.from_numpy(a)[None, None]).softmax(2)[0].numpy()     # (T, K)
        sc = w / a.shape[1]

        def fx(f_):                                       # output frame -> x in the line image
            return min(w, 4 * f_ * sc)
        chars = [dict(c=self.l2c[l], s=s_, e=e_, conf=cf, x0=fx(s_), x1=fx(e_ + 1)) for l, s_, e_, cf in N.greedy(probs)]
        return "".join(d["c"] for d in chars), chars, probs.T, fx


# ------------------------------------------------------------------ statistics
def page_sums(rows, nospace=False):
    """rows: [(page, hyp, ref)] -> {page: [edits, n]}"""
    out = collections.defaultdict(lambda: [0, 0])
    for p, h, r in rows:
        if nospace:
            h, r = h.replace(" ", ""), r.replace(" ", "")
        out[p][0] += C.lev(h, r)
        out[p][1] += len(r)
    return out


def cer_ci(rows, nospace=False, seed=C.SEED):
    ps = page_sums(rows, nospace)
    pages = sorted(ps)
    E = np.array([ps[p][0] for p in pages], float)
    N = np.array([ps[p][1] for p in pages], float)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(pages), len(pages))
        bs.append(E[i].sum() / N[i].sum())
    return dict(cer=float(E.sum() / N.sum()), edits=int(E.sum()), ref=int(N.sum()),
                ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], n_pages=len(pages))


def derangement_other_page(items, rng):
    """permutation j(i) with page(j) != page(i)"""
    n = len(items)
    for _ in range(1000):
        perm = list(range(n))
        rng.shuffle(perm)
        for i in range(n):
            if items[perm[i]][0] == items[i][0]:
                for _t in range(500):
                    o = rng.randrange(n)
                    if items[perm[o]][0] != items[i][0] and items[perm[i]][0] != items[o][0]:
                        perm[i], perm[o] = perm[o], perm[i]
                        break
        if all(items[perm[i]][0] != items[i][0] for i in range(n)):
            return perm
    raise RuntimeError("no derangement")


# ------------------------------------------------------------------ alignment helpers
def per_ref(hyp, ref):
    """For each reference index j: ('=', hyp index) / ('S', hyp index) / ('D', None);
    plus the list of inserted hyp indices with the ref index they precede."""
    _, ops = C.levenshtein_ops(hyp, ref)
    m, ins = {}, []
    nxt = 0
    for op, a, b, ai, bi in ops:
        if op in "=S":
            m[bi] = (op, ai); nxt = bi + 1
        elif op == "D":
            m[bi] = ("D", None); nxt = bi + 1
        else:
            ins.append((ai, nxt))
    return m, ins


def ink_gap(img, x0, x1, p_rows, ink_thr=160):
    """longest run of ink-free columns between x0 and x1 in the x-height band (pixels)."""
    a, b = int(max(0, min(x0, x1))), int(min(img.shape[1], max(x0, x1)))
    if b - a < 1:
        return 0
    band = img[p_rows[0]:p_rows[1], a:b]
    empty = (band < ink_thr).sum(0) == 0
    best = cur = 0
    for e in empty:
        cur = cur + 1 if e else 0
        best = max(best, cur)
    return best


def spearman(a, b):
    r = SS.spearmanr(a, b)
    return dict(rho=float(r.statistic), p=float(r.pvalue), n=len(a))


def mannwhitney(a, b):
    r = SS.mannwhitneyu(a, b, alternative="two-sided")
    return dict(U=float(r.statistic), p=float(r.pvalue), n=[len(a), len(b)])


def main():
    LN = json.loads((C.RESULTS / "lines46.json").read_text())
    meta = {l["name"]: l for l in LN["lines"]}
    SP = C.VAR / "splits"
    test = [pathlib_name(f) for f in (SP / "voy_test.lst").read_text().split()]
    train = [pathlib_name(f) for f in (SP / "voy_train.lst").read_text().split()]
    out = {}

    # ---------------- O1 control
    ctl_meta = {r["name"]: r for r in json.loads((C.RESULTS / "control_lines46.json").read_text())["lines"]}
    rd = Reader(best_weights("ctl"), kind="ctl")
    rows = []
    for f in (SP / "ctl_test.lst").read_text().split():
        nm = pathlib_name(f)
        h, _, _, _ = rd.read(f)
        rows.append((ctl_meta[nm]["page"], h, ctl_meta[nm]["text"]))
    out["O1_control"] = dict(with_spaces=cer_ci(rows), glyph_only=cer_ci(rows, True), n_lines=len(rows),
                             pass_rule="CER with spaces <= 0.15",
                             examples=[dict(hyp=h, ref=r) for _, h, r in rows[:8]])
    out["O1_control"]["pass"] = out["O1_control"]["with_spaces"]["cer"] <= 0.15
    print("control", out["O1_control"]["with_spaces"])

    # ---------------- Voynich model on the test pages
    rd = Reader(best_weights("voy"))
    space_lab = rd.space
    reads = {}
    for nm in test:
        h, chars, probs, fx = rd.read(C.VAR / "lines" / f"{nm}.png")
        reads[nm] = (h, chars, probs, fx)
    zl_rows = [(meta[n]["page"], reads[n][0], meta[n]["zl"]) for n in test]
    rf_ok = [n for n in test if meta[n]["rf"] and not meta[n]["rf_q"]]
    rf_rows = [(meta[n]["page"], reads[n][0], meta[n]["rf"]) for n in rf_ok]
    rff_rows = [(meta[n]["page"], reads[n][0], C.fold_rf(meta[n]["rf"])) for n in rf_ok]
    O2 = dict(n_lines=len(test), n_lines_rf=len(rf_ok),
              vs_zl=dict(with_spaces=cer_ci(zl_rows), glyph_only=cer_ci(zl_rows, True)),
              vs_zl_on_rf_lines=dict(with_spaces=cer_ci([(meta[n]["page"], reads[n][0], meta[n]["zl"]) for n in rf_ok]),
                                     glyph_only=cer_ci([(meta[n]["page"], reads[n][0], meta[n]["zl"]) for n in rf_ok], True)),
              vs_rf1b_raw=dict(with_spaces=cer_ci(rf_rows), glyph_only=cer_ci(rf_rows, True)),
              vs_rf1b_folded=dict(with_spaces=cer_ci(rff_rows), glyph_only=cer_ci(rff_rows, True)))
    # word level (descriptive): WER = word edits / ZL words; RF1b folded vs ZL as the yardstick
    def wer(rows):
        e = n = 0
        for _, h, r in rows:
            e += C.lev(h.split(), r.split()); n += len(r.split())
        return dict(wer=e / n, word_acc=1 - e / n, edits=e, ref_words=n)
    O2["word_level"] = dict(model_vs_zl=wer(zl_rows),
                            model_vs_zl_on_rf_lines=wer([(meta[n]["page"], reads[n][0], meta[n]["zl"]) for n in rf_ok]),
                            rf1b_folded_vs_zl=wer([(meta[n]["page"], C.fold_rf(meta[n]["rf"]), meta[n]["zl"]) for n in rf_ok]))
    # yardstick: RF1b vs ZL
    y_raw = [(meta[n]["page"], meta[n]["rf"], meta[n]["zl"]) for n in rf_ok]
    y_fold = [(meta[n]["page"], C.fold_rf(meta[n]["rf"]), meta[n]["zl"]) for n in rf_ok]
    O2["Y_rf1b_vs_zl"] = dict(raw=dict(with_spaces=cer_ci(y_raw), glyph_only=cer_ci(y_raw, True)),
                              folded=dict(with_spaces=cer_ci(y_fold), glyph_only=cer_ci(y_fold, True)))
    # per stratum
    strata = collections.defaultdict(list)
    for n in test:
        strata[f"h{meta[n]['hd']}|{meta[n]['se']}"].append((meta[n]["page"], reads[n][0], meta[n]["zl"]))
    O2["per_stratum_vs_zl"] = {k: dict(with_spaces=C.cer([(h, r) for _, h, r in v])[2],
                                       glyph_only=C.cer([(h, r) for _, h, r in v], True)[2],
                                       n_lines=len(v), n_pages=len({p for p, _, _ in v})) for k, v in sorted(strata.items())}
    # train pages (descriptive: fit on seen pages)
    tr_rows = []
    for nm in train[::3]:
        h, _, _, _ = rd.read(C.VAR / "lines" / f"{nm}.png")
        tr_rows.append((meta[nm]["page"], h, meta[nm]["zl"]))
    O2["train_pages_every_3rd_line_vs_zl"] = dict(with_spaces=C.cer([(h, r) for _, h, r in tr_rows])[2], n_lines=len(tr_rows))
    print("voy vs zl", O2["vs_zl"]["with_spaces"]["cer"], "glyph", O2["vs_zl"]["glyph_only"]["cer"],
          "rf fold glyph", O2["vs_rf1b_folded"]["glyph_only"]["cer"], "Y", O2["Y_rf1b_vs_zl"]["folded"]["glyph_only"]["cer"])

    # ---------------- N2 evaluation null (30 seeds)
    items = [(meta[n]["page"], reads[n][0], meta[n]["zl"]) for n in test]
    real = O2["vs_zl"]["with_spaces"]["cer"]
    vals, vals_g = [], []
    for s in range(N_PERM):
        perm = derangement_other_page(items, random.Random(C.SEED + 5000 + s))
        pr = [(items[i][1], items[perm[i]][2]) for i in range(len(items))]
        vals.append(C.cer(pr)[2])
        vals_g.append(C.cer(pr, True)[2])
    mu, sd = float(np.mean(vals)), float(np.std(vals, ddof=1))
    O2["N2_eval_null"] = dict(seeds=N_PERM, mean=mu, sd=sd, min=float(min(vals)), z=(real - mu) / sd, ratio=real / mu,
                              real_below_every_seed=bool(real < min(vals)),
                              glyph_only=dict(mean=float(np.mean(vals_g)), sd=float(np.std(vals_g, ddof=1)),
                                              z=(O2["vs_zl"]["glyph_only"]["cer"] - np.mean(vals_g)) / np.std(vals_g, ddof=1)))

    # ---------------- N1 training nulls
    n1 = {}
    for k in range(3):
        run = f"null{k}"
        try:
            rdn = Reader(best_weights(run))
        except SystemExit:
            n1[run] = None
            continue
        rows_n = []
        for nm in test:
            h, _, _, _ = rdn.read(C.VAR / "lines" / f"{nm}.png")
            rows_n.append((meta[nm]["page"], h, meta[nm]["zl"]))
        n1[run] = dict(with_spaces=cer_ci(rows_n), glyph_only=cer_ci(rows_n, True),
                       mean_output_len=float(np.mean([len(h) for _, h, _ in rows_n])),
                       examples=[C.readable(h) for _, h, _ in rows_n[:3]])
        print(run, n1[run]["with_spaces"]["cer"])
    O2["N1_training_nulls"] = n1
    done = [v for v in n1.values() if v]
    O2["N1_fail_as_required"] = bool(done) and all(v["with_spaces"]["cer"] >= 0.60 and v["with_spaces"]["cer"] >= 2 * real for v in done)
    O2["reads_the_script"] = bool(out["O1_control"]["pass"] and O2["N1_fail_as_required"] and O2["N2_eval_null"]["real_below_every_seed"]
                                  and O2["N2_eval_null"]["z"] <= -5)
    out["O2_voynich"] = O2

    # ---------------- O3 confusion
    conf = collections.Counter()
    ref_count = collections.Counter()
    for n in test:
        h, r = reads[n][0], meta[n]["zl"]
        ref_count.update(r)
        _, ops = C.levenshtein_ops(h, r)
        for op, a, b, _, _ in ops:
            if op == "S":
                conf[(C.unit_name(b), C.unit_name(a))] += 1
            elif op == "D":
                conf[(C.unit_name(b), "<del>")] += 1
            elif op == "I":
                conf[("<ins>", C.unit_name(a))] += 1
    names = sorted({C.unit_name(c) for c in ref_count} | {k[1] for k in conf} | {k[0] for k in conf})
    nref = {C.unit_name(c): v for c, v in ref_count.items()}
    top = [dict(zl=k[0], model=k[1], n=v, share_of_zl_unit=(v / nref[k[0]]) if k[0] in nref else None)
           for k, v in conf.most_common(40)]
    per_unit = {}
    for c, n_r in ref_count.items():
        nm = C.unit_name(c)
        err = sum(v for k, v in conf.items() if k[0] == nm)
        per_unit[nm] = dict(n_ref=n_r, errors=err, error_rate=err / n_r)
    C.dump(C.RESULTS / "confusion46.json", dict(note="rows = ZL unit, cols = model unit; <del> = model missed the unit, <ins> = model added a unit",
                                                matrix={f"{a}->{b}": v for (a, b), v in sorted(conf.items(), key=lambda kv: -kv[1])},
                                                top=top, per_unit=dict(sorted(per_unit.items(), key=lambda kv: -kv[1]["n_ref"]))))
    out["O3_top_confusions"] = top[:20]

    # ---------------- O4 disagreements, O5 spaces, O6 transcription
    dis, sp_rows, missed, n_units, transcription = [], [], [], 0, []
    for n in test:
        h, chars, probs, fx = reads[n]
        zl = meta[n]["zl"]
        rf = C.fold_rf(meta[n]["rf"]) if meta[n]["rf"] and not meta[n]["rf_q"] else None
        mz, ins = per_ref(h, zl)
        mr = per_ref(rf, zl)[0] if rf is not None else None
        img = np.array(Image.open(C.VAR / "lines" / f"{n}.png"))
        p = meta[n]["box"]["p"]
        cyc = meta[n]["box"]["cy"] - meta[n]["box"]["r0"]
        band = (int(max(0, cyc - 0.24 * p)), int(min(img.shape[0], cyc + 0.24 * p)))
        n_units += len(zl)
        transcription.append(dict(line=meta[n]["id"], page=meta[n]["page"], model=C.readable(h), zl=C.readable(zl),
                                  rf1b=C.readable(meta[n]["rf"]) if meta[n]["rf"] else None,
                                  units=[dict(u=C.unit_name(d["c"]), conf=round(d["conf"], 4), frames=[d["s"], d["e"]],
                                              x=[round(d["x0"], 1), round(d["x1"], 1)]) for d in chars]))
        # O4
        if mr is not None:
            for j, zc in enumerate(zl):
                if zc == " ":
                    continue
                op, ai = mz.get(j, ("D", None))
                if op != "S":
                    continue
                mc = h[ai]
                rop, rai = mr.get(j, ("D", None))
                rc = rf[rai] if rop in "=S" else None
                if mc == rc:
                    continue
                # word context in ZL
                a = zl.rfind(" ", 0, j) + 1
                b = zl.find(" ", j)
                b = len(zl) if b < 0 else b
                ctx = all(mz.get(k, ("D", None))[0] == "=" for k in (j - 1, j + 1) if 0 <= k < len(zl))
                dis.append(dict(line=meta[n]["id"], name=n, page=meta[n]["page"], j=j, zl=C.unit_name(zc), rf1b=C.unit_name(rc) if rc else "<none>", clean_context=ctx,
                                model=C.unit_name(mc), conf=chars[ai]["conf"], cls="a" if rc == zc else "b",
                                zl_word=C.readable(zl[a:b]), x0=chars[ai]["x0"], x1=chars[ai]["x1"], p=p, cy=cyc,
                                hd=meta[n]["hd"], se=meta[n]["se"]))
        # O5
        kinds = meta[n]["zl_kinds"]
        k_i = 0
        for j, zc in enumerate(zl):
            if zc != " ":
                continue
            kind = kinds[k_i]; k_i += 1
            if kind == "draw":
                continue
            op, ai = mz.get(j, ("D", None))
            emitted = op == "="
            lo, hi = mz.get(j - 1, ("D", None)), mz.get(j + 1, ("D", None))
            post = gap = None
            if lo[0] in "=S" and hi[0] in "=S":
                c1, c2 = chars[lo[1]], chars[hi[1]]
                f0, f1 = min(c1["e"], c2["s"]), max(c1["e"], c2["s"])
                post = float(probs[space_lab, f0:f1 + 1].max()) if space_lab is not None else None
                gap = ink_gap(img, c1["x1"], c2["x0"], band) / p
            sp_rows.append(dict(page=meta[n]["page"], line=meta[n]["id"], kind=kind, emitted=emitted, post=post, gap=gap))
        for ai, before in ins:
            if h[ai] == " ":
                missed.append(dict(line=meta[n]["id"], before_zl_index=before, conf=chars[ai]["conf"],
                                   context=C.readable(zl[max(0, before - 6):before]) + "|" + C.readable(zl[before:before + 6])))
    dis.sort(key=lambda d: (not d["clean_context"], -d["conf"]))      # clean-context candidates first (Deviation 3)
    C.dump(C.RESULTS / "disagreements46.json", dict(rule="model unit (substitution vs ZL) differs from ZL and from RF1b (folded) at the same ZL position; ranked by model confidence",
                                                    n_total=len(dis), n_class_a=sum(d["cls"] == "a" for d in dis),
                                                    n_class_b=sum(d["cls"] == "b" for d in dis),
                                                    n_clean_context=sum(d["clean_context"] for d in dis),
                                                    n_clean_a=sum(d["clean_context"] and d["cls"] == "a" for d in dis),
                                                    n_clean_b=sum(d["clean_context"] and d["cls"] == "b" for d in dis),
                                                    by_pair_clean=collections.Counter(f"zl {d['zl']} / rf {d['rf1b']} / model {d['model']}" for d in dis if d["clean_context"]).most_common(25),
                                                    by_pair_a=collections.Counter(f"{d['zl']}->{d['model']}" for d in dis if d["cls"] == "a").most_common(20),
                                                    by_pair_b=collections.Counter(f"zl {d['zl']} / rf {d['rf1b']} / model {d['model']}" for d in dis if d["cls"] == "b").most_common(20),
                                                    top=dis[:50], all=dis))
    out["O4_disagreements"] = dict(n_total=len(dis), n_class_a=sum(d["cls"] == "a" for d in dis), n_class_b=sum(d["cls"] == "b" for d in dis),
                                   n_conf_ge_0_9=sum(d["conf"] >= 0.9 for d in dis),
                                   n_clean_context=sum(d["clean_context"] for d in dis),
                                   n_clean_conf_ge_0_9=sum(d["clean_context"] and d["conf"] >= 0.9 for d in dis))

    # spaces stats
    def rate(rows, kind):
        r = [x for x in rows if x["kind"] == kind]
        return (sum(x["emitted"] for x in r) / len(r)) if r else float("nan"), len(r)
    rd_, nd = rate(sp_rows, "dot")
    rc_, nc = rate(sp_rows, "comma")
    pages = sorted({x["page"] for x in sp_rows})
    byp = {p: [x for x in sp_rows if x["page"] == p] for p in pages}
    rng = np.random.default_rng(C.SEED)
    diffs = []
    for _ in range(N_BOOT):
        smp = [x for i in rng.integers(0, len(pages), len(pages)) for x in byp[pages[i]]]
        a, _ = rate(smp, "dot"); b, _ = rate(smp, "comma")
        if not (np.isnan(a) or np.isnan(b)):
            diffs.append(a - b)
    post = {k: [x["post"] for x in sp_rows if x["kind"] == k and x["post"] is not None] for k in ("dot", "comma")}
    gaps = {k: [x["gap"] for x in sp_rows if x["kind"] == k and x["gap"] is not None] for k in ("dot", "comma")}
    pp = [(x["post"], x["gap"]) for x in sp_rows if x["post"] is not None]
    O5 = dict(n_dot=nd, n_comma=nc, rate_dot=rd_, rate_comma=rc_, diff=rd_ - rc_,
              diff_ci95=[float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
              H_sp_supported=bool(np.percentile(diffs, 2.5) > 0),
              posterior_median=dict(dot=float(np.median(post["dot"])), comma=float(np.median(post["comma"]))),
              posterior_mean=dict(dot=float(np.mean(post["dot"])), comma=float(np.mean(post["comma"]))),
              posterior_mw=mannwhitney(post["dot"], post["comma"]),
              gap_median_p=dict(dot=float(np.median(gaps["dot"])), comma=float(np.median(gaps["comma"]))),
              gap_mw=mannwhitney(gaps["dot"], gaps["comma"]),
              validity_spearman_post_vs_gap=spearman([a for a, _ in pp], [b for _, b in pp]),
              model_spaces_where_zl_has_none=len(missed), per_1000_zl_units=1000 * len(missed) / n_units,
              missed_examples=sorted(missed, key=lambda d: -d["conf"])[:25])
    out["O5_spaces"] = {k: v for k, v in O5.items() if k != "missed_examples"}
    C.dump(C.RESULTS / "spaces46.json", dict(O5, rows=sp_rows))
    C.dump(C.RESULTS / "heldout_transcription.json", dict(model=str(best_weights("voy").relative_to(C.BASE)),
                                                          note="model reading of the 257 held-out test lines; conf = max softmax of the unit; frames = CTC output frames; x = pixel span in var/round46/lines/<page>_<n>.png",
                                                          lines=transcription))
    C.dump(C.RESULTS / "eval46.json", out)
    print(json.dumps(out["O5_spaces"], indent=1)[:1500])


def pathlib_name(f):
    return os.path.basename(f)[:-4]


if __name__ == "__main__":
    main()
