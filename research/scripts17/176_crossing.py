#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 6: construction bars, crossings, elongation and tone.

Every gallows on a mapped line has its construction measured (gallows17.stroke.gallows_form).
The STANDARD form of a glyph type is the median over the ordinary gallows of that type on the
same page (not in a paragraph-initial word; hand, then whole corpus, when the page has < 3).
A paragraph-initial gallows is then described against that standard:
    built-in   its bar count, bar length and reach are those of the standard form
    extended   its top reaches more than EXT_FACTOR x the standard length, or 0.5 line heights beyond it
    extra bar  it has more bars through its stems than the standard form
and each glyph under the stroke is 'above' / 'touched' / 'crossed' (gallows17.crossing).
Writes results17/crossing.json."""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from gallows17 import config as C, stats as S

EXT_FACTOR = 1.5
KEYS = ("length", "height", "ext_right", "n_bars", "tone")


def standards(recs):
    pools = collections.defaultdict(list)
    for r in recs:
        for f in r.get("forms", []):
            if r["pi"] and f["w"] == 0:
                continue
            for key in ((r["page"], f["type"]), ("hand", r["hd"], f["type"]), ("all", f["type"])):
                pools[key].append(f)
    def std(page, hand, typ):
        for key in ((page, typ), ("hand", hand, typ), ("all", typ)):
            fs = pools.get(key, [])
            if len(fs) >= 3:
                d = {k: float(np.median([f[k] for f in fs if f.get(k) is not None])) for k in KEYS}
                d["n"], d["level"] = len(fs), ("page" if key[0] == page else key[0])
                return d
        return None
    return std, pools


def main():
    recs = json.loads((C.RESULTS / "measure.json").read_text())["records"]
    std, pools = standards(recs)
    out = {}
    # ---------------- every gallows: height and bars relative to its page standard ----------------
    rows = []
    for r in recs:
        for f in r.get("forms", []):
            s = std(r["page"], r["hd"], f["type"])
            if not s or s["height"] <= 0:
                continue
            rows.append(dict(line_id=r["line_id"], page=r["page"], hd=r["hd"], se=r["se"], type=f["type"], w=f["w"], i=f["i"],
                             word=r["words"][f["w"]], pi_word=bool(r["pi"] and f["w"] == 0), li_word=bool(f["w"] == 0),
                             top=bool(r["geo"]["top"]), space=f["space_above"], rel_h=f["height"] / s["height"],
                             rel_len=f["length"] / max(s["length"], 1e-6), n_bars=f["n_bars"], std_bars=s["n_bars"],
                             tone=f["tone"], rel_tone=(f["tone"] / s["tone"]) if (f["tone"] and s["tone"]) else None,
                             touches=f["touches_zone_top"], height=f["height"], length=f["length"], ext_right=f["ext_right"],
                             std_len=s["length"], std_ext=s["ext_right"], level=s["level"]))
    out["n_gallows_measured"] = len(rows)
    out["standard_forms_corpus"] = {t: {k: float(np.median([f[k] for f in pools[("all", t)] if f.get(k) is not None])) for k in KEYS} | dict(n=len(pools[("all", t)]))
                                    for t in ("p", "f", "t", "k", "cth", "ckh") if pools.get(("all", t))}
    # ---------------- elongation (litterae elongatae?) ----------------
    X = np.array([[1.0, r["pi_word"], r["li_word"] and not r["pi_word"], r["top"], r["space"]] for r in rows], float)
    y = np.log(np.array([max(r["rel_h"], 1e-3) for r in rows]))
    names = ["intercept", "paragraph-initial word", "other line-initial word", "first line of a block", "free space above (0-1)"]
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    rng = np.random.default_rng(C.SEED)
    pages = np.array([r["page"] for r in rows])
    up = np.unique(pages)
    idx = {u: np.nonzero(pages == u)[0] for u in up}
    boot = []
    for _ in range(2000):
        pick = np.concatenate([idx[u] for u in rng.choice(up, len(up))])
        boot.append(np.linalg.lstsq(X[pick], y[pick], rcond=None)[0])
    boot = np.array(boot)
    out["elongation"] = dict(
        n=len(rows), target="log(ascender height / page median for the glyph type)",
        coefficients={n: dict(effect_pct=float(100 * (np.exp(b) - 1)), ci95_pct=[float(100 * (np.exp(np.percentile(boot[:, i], 2.5)) - 1)),
                                                                             float(100 * (np.exp(np.percentile(boot[:, i], 97.5)) - 1))])
                      for i, (n, b) in enumerate(zip(names, beta)) if i > 0},
        median_rel_height={"paragraph-initial word": float(np.median([r["rel_h"] for r in rows if r["pi_word"]] or [np.nan])),
                           "other line-initial word": float(np.median([r["rel_h"] for r in rows if r["li_word"] and not r["pi_word"]] or [np.nan])),
                           "mid-line, first line of block": float(np.median([r["rel_h"] for r in rows if not r["li_word"] and r["top"]] or [np.nan])),
                           "mid-line, other lines": float(np.median([r["rel_h"] for r in rows if not r["li_word"] and not r["top"]] or [np.nan]))},
        note="heights on lines under writing are capped by the clipped trace zone, so 'first line' and 'free space' partly measure the method; "
             "the paragraph-initial effect is estimated with both in the model")
    tall = sorted([r for r in rows if r["rel_h"] >= 1.6 and not r["touches"] is None], key=lambda r: -r["rel_h"])
    out["tallest"] = [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k in
                       ("line_id", "type", "word", "w", "pi_word", "top", "space", "rel_h", "rel_tone")} for r in tall[:25]]
    wc = collections.Counter(r["word"] for r in tall)
    out["tall_by_position"] = dict(n=len(tall), paragraph_initial_word=sum(r["pi_word"] for r in tall), first_line=sum(r["top"] for r in tall),
                                   mid_line=sum(not r["li_word"] for r in tall), repeated_words={w: c for w, c in wc.items() if c >= 2})
    # tone: stems much fainter or darker than their line, relative to the page's usual ratio
    rt = np.array([r["rel_tone"] for r in rows if r["rel_tone"]])
    lo, hi = np.percentile(rt, [1, 99])
    out["tone"] = dict(n=len(rt), median=float(np.median(rt)), p1=float(lo), p99=float(hi),
                       flagged=[dict(line_id=r["line_id"], type=r["type"], word=r["word"], rel_tone=round(r["rel_tone"], 2), rel_h=round(r["rel_h"], 2))
                                for r in rows if r["rel_tone"] and (r["rel_tone"] <= min(lo, 0.7) or r["rel_tone"] >= max(hi, 1.4))][:30],
                       note="a darker or fainter ascender than the rest of its line; candidates only, tone alone cannot date a stroke")
    # extra bars anywhere (Owner's crossed-gallows crop is of this kind)
    xb = [r for r in rows if r["n_bars"] > r["std_bars"] and r["n_bars"] >= 2]
    out["extra_bars"] = dict(n=len(xb), share=len(xb) / max(1, len(rows)), by_type=dict(collections.Counter(r["type"] for r in xb)),
                             by_position=dict(paragraph_initial_word=sum(r["pi_word"] for r in xb), other_line_initial=sum(r["li_word"] and not r["pi_word"] for r in xb),
                                              mid_line=sum(not r["li_word"] for r in xb)),
                             base_rate_by_position=dict(paragraph_initial_word=sum(r["pi_word"] for r in rows), other_line_initial=sum(r["li_word"] and not r["pi_word"] for r in rows),
                                                        mid_line=sum(not r["li_word"] for r in rows)),
                             cases=[dict(line_id=r["line_id"], type=r["type"], word=r["word"], w=r["w"], n_bars=r["n_bars"]) for r in xb[:40]])
    # ---------------- paragraph-initial gallows against the standard, and crossings ----------------
    pi = [r for r in S.usable([r for r in recs if r["pi"]], tiers=("count", "prefix")) if r["gallows_i"] is not None]
    cls_rows, kinds = [], collections.Counter()
    glyph_events = []
    for r in pi:
        st = r["stroke"]
        s = std(r["page"], r["hd"], r["gallows"])
        if not s:
            continue
        Lp = (st["xr"] - st["leg"]) / r["p"]
        extended = Lp > EXT_FACTOR * s["length"] or Lp > s["length"] + 0.5
        extra = st["n_bars"] > s["n_bars"] and st["n_bars"] >= 2
        kind = "extra bar" if extra else ("extended" if extended else "built-in (standard form)")
        kinds[kind] += 1
        reach = st["leg"] + s["length"] * r["p"]              # how far the standard form of this glyph would reach
        ev = []
        for wi, wd in enumerate(r["cross"]):
            for gi, c in enumerate(wd):
                if wi == 0 and gi <= r["gallows_i"]:
                    continue                                   # the gallows itself (and anything before it)
                if c["cls"] == "none":
                    continue
                xa, xb_ = r["glyphs"][wi][gi]
                zone = "within the standard reach" if (xa + xb_) / 2 <= reach else "beyond the standard reach"
                e = dict(line_id=r["line_id"], w=wi, g=gi, sym=r["units"][wi][gi], cls=c["cls"], where=c.get("where"), zone=zone,
                         word=r["words"][wi], kind=kind)
                ev.append(e)
                glyph_events.append((r, e))
        cls_rows.append(dict(line_id=r["line_id"], gallows=r["gallows"], kind=kind, length=round(Lp, 2), std_length=round(s["length"], 2),
                             n_bars=st["n_bars"], std_bars=s["n_bars"], std_level=s["level"],
                             under=[f'{e["sym"]}:{e["cls"]}' for e in ev]))
    out["paragraph_initial_forms"] = dict(n=len(cls_rows), kinds=dict(kinds), rows=cls_rows)
    tab = collections.defaultdict(collections.Counter)
    for r, e in glyph_events:
        tab[e["zone"]][e["cls"]] += 1
    out["glyphs_under_strokes"] = {z: dict(c) for z, c in tab.items()}
    out["through_neighbour"] = [e for _, e in glyph_events if e["cls"] == "crossed"]
    out["touched"] = [e for _, e in glyph_events if e["cls"] == "touched"]
    # systematicity: keep strokes and positions, shuffle the glyph labels within each line
    E = [(r, e) for r, e in glyph_events]
    def stat(labels):
        c = collections.Counter(l for l, (_, e) in zip(labels, E) if e["cls"] in ("crossed", "touched"))
        t = collections.Counter(labels)
        tot_c, tot = sum(c.values()), len(labels)
        if not tot_c:
            return 0.0, c
        return float(sum((c[k] - t[k] * tot_c / tot) ** 2 / max(t[k] * tot_c / tot, 1e-9) for k in t)), c
    obs, cobs = stat([e["sym"] for _, e in E])
    rng = np.random.default_rng(C.SEED + 9)
    by_line = collections.defaultdict(list)
    for k, (r, e) in enumerate(E):
        by_line[r["line_id"]].append(k)
    line_syms = {r["line_id"]: [u for us in r["units"][:r["n_valid"]] for u in us] for r, _ in E}
    null = []
    for _ in range(C.N_PERM):
        lab = [None] * len(E)
        for lid, ks in by_line.items():
            pool = rng.permutation(line_syms[lid])
            for j, k in enumerate(ks):
                lab[k] = pool[j % len(pool)]
        null.append(stat(lab)[0])
    out["systematicity"] = dict(n_glyphs_under_strokes=len(E), n_touched_or_crossed=int(sum(cobs.values())), by_glyph=dict(cobs.most_common()),
                                glyphs_available=dict(collections.Counter(e["sym"] for _, e in E).most_common()),
                                chi2=obs, p=S.p_upper(obs, null) if E else None,
                                note="a stroke can only meet glyphs tall enough to reach it, so tall glyphs are expected to lead whatever the intent")
    # effect: words with a crossed/touched glyph against the same word types elsewhere
    allw = collections.Counter(w for r in recs for w in r["words"])
    li = collections.Counter(r["words"][0] for r in recs)
    out["effect"] = [dict(word=e["word"], sym=e["sym"], cls=e["cls"], line_id=e["line_id"], word_position=e["w"] + 1,
                          same_word_on_mapped_pages=allw[e["word"]], of_which_line_initial=li[e["word"]])
                     for _, e in glyph_events if e["cls"] in ("crossed", "touched")]
    (C.RESULTS / "crossing.json").write_text(json.dumps(out, indent=1))
    for k in ("n_gallows_measured", "standard_forms_corpus", "elongation", "tall_by_position", "extra_bars", "glyphs_under_strokes", "systematicity"):
        print(k, json.dumps(out[k])[:1500])
    print("kinds", out["paragraph_initial_forms"]["kinds"])
    print("through", out["through_neighbour"][:12])
    print("tone", json.dumps(out["tone"])[:900])
    print("tallest", out["tallest"][:10])
    print("effect", out["effect"][:12])


if __name__ == "__main__":
    main()
