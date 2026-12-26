#!/usr/bin/env python3
"""Stage 3: the pre-registered primary test and where the misses land.
Reads results17/measure.json; writes results17/primary.json."""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from gallows17 import config as C, stats as S


def block(recs, n=C.N_PERM, tol=C.TOL_PX, strata_key=None, xr_key=None):
    V = []
    for r in recs:
        v = S.view(r)
        if xr_key and r["stroke"].get(xr_key) is not None:
            v["xr"] = r["stroke"][xr_key]
            v["L"] = (v["xr"] - v["leg"]) / v["p"]
        V.append(v)
    if not V:
        return dict(n=0)
    s = S.summarise(V, n=n, tol=tol, strata=[r[strata_key] for r in recs] if strata_key else None)
    s["verdict"] = S.verdict(s)
    s["landing"] = dict(collections.Counter(S.landing(v, v["xr"], tol) for v in V).most_common())
    return s


def later_first(v, x):
    return any(S.is_hit(x, f) for f in v["firsts"])


ZONE = ("gallows word: last glyph", "gap after the gallows word", "next word: first glyph", "next word: last glyph",
        "later gap", "later word: first glyph", "later word: last glyph")


def boundary_zone(v, x):
    """POST HOC (defined after the primary result was seen): the endpoint lies anywhere from the last
    glyph of a word to the first glyph of the next one."""
    return S.landing(v, x) in ZONE


def main():
    recs = [r for r in json.loads((C.RESULTS / "measure.json").read_text())["records"] if r["pi"]]
    L = lambda r: (r["stroke"]["xr"] - r["stroke"]["leg"]) / r["p"]
    U = S.usable(recs)
    ext = [r for r in U if L(r) >= C.EXTENDED_MIN]
    free = [r for r in U if not r["stroke"]["clipped"]]
    out = dict(
        funnel=dict(
            paragraph_starts_in_transcription=713,
            on_mapped_pages=len(recs),
            first_word_has_gallows=sum(r["gallows_i"] is not None for r in recs),
            stroke_traced=sum(r["stroke"] is not None for r in recs),
            mapping_tier=dict(collections.Counter(str(r["tier"]) for r in recs)),
            usable_primary=len(U), usable_extended=len(ext), usable_unclipped=len(free),
            set_aside_for_noise=sum(1 for r in recs if r.get("stroke") and r["tier"] == "count" and r["stroke"]["noise"] > C.MAX_NOISE),
            by_hand=dict(collections.Counter(str(r["hd"]) for r in U)), by_section=dict(collections.Counter(str(r["se"]) for r in U)),
            by_language=dict(collections.Counter(str(r["cu"]) for r in U))),
        all=block(U), extended=block(ext), unclipped=block(free),
        unclipped_extended=block([r for r in free if L(r) >= C.EXTENDED_MIN]),
    )
    deciding = "extended" if len(ext) >= C.MIN_N_SUBSET else "all"
    out["deciding_set"] = deciding
    out["verdict"] = out[deciding]["verdict"]
    # ---- sensitivity (none of these decides anything) ----
    U2 = S.usable(recs, tiers=("count", "prefix"))
    out["sensitivity"] = dict(
        tol_0px=block(U, tol=0), tol_12px=block(U, tol=12),
        swaps_within_hand=block(U, strata_key="hd"),
        both_mapping_tiers=block(U2), both_mapping_tiers_extended=block([r for r in U2 if L(r) >= C.EXTENDED_MIN]),
        no_noise_gate=block(S.usable(recs, max_noise=None)),
        unclipped_trace_everywhere=block(U, xr_key="xr_unclipped"),
        strict_pages_only=block([r for r in U if r["mode"] == "strict"]))
    # ---- exploratory: first glyph of ANY following word ----
    V = [S.view(r) for r in U]
    obs = sum(later_first(v, v["xr"]) for v in V)
    nb = S.null_b(V, score=later_first)
    out["exploratory_any_following_word_first_glyph"] = dict(
        n=len(V), hits=int(obs), hit_rate=obs / max(1, len(V)), null_b_rate=float(nb.mean() / max(1, len(V))), p_b=S.p_upper(obs, nb),
        note="not pre-registered; only words inside the checked part of the line count")
    Ve = [S.view(r) for r in ext]
    if Ve:
        obs = sum(later_first(v, v["xr"]) for v in Ve)
        nb = S.null_b(Ve, score=later_first)
        out["exploratory_any_following_word_first_glyph"]["extended"] = dict(
            n=len(Ve), hits=int(obs), null_b_rate=float(nb.mean() / len(Ve)), p_b=S.p_upper(obs, nb))
    # ---- post hoc: word-boundary zone ----
    pz = {}
    for name, rs in (("all", U), ("extended", ext), ("unclipped", free), ("unclipped_extended", [r for r in free if L(r) >= C.EXTENDED_MIN])):
        Vz = [S.view(r) for r in rs]
        if not Vz:
            continue
        obs = sum(boundary_zone(v, v["xr"]) for v in Vz)
        nb = S.null_b(Vz, score=boundary_zone, n=2000)
        pz[name] = dict(n=len(Vz), in_zone=int(obs), share=obs / len(Vz), null_b_share=float(nb.mean() / len(Vz)), p_b=S.p_upper(obs, nb))
    out["post_hoc_word_boundary_zone"] = dict(sets=pz, note="defined AFTER the primary result was seen; a lead, not a test")
    # ---- per hand / section / language ----
    out["by_group"] = {}
    for key in ("hd", "se", "cu"):
        for val in sorted(set(str(r[key]) for r in U)):
            sub = [r for r in U if str(r[key]) == val]
            hits = sum(S.is_hit(r["stroke"]["xr"], r["g2"]) for r in sub)
            out["by_group"][f"{key}={val}"] = dict(n=len(sub), hits=hits, extended=sum(L(r) >= C.EXTENDED_MIN for r in sub),
                                                  median_length=float(np.median([L(r) for r in sub])))
    # ---- per-paragraph table ----
    out["paragraphs"] = [dict(line_id=r["line_id"], hand=r["hd"], section=r["se"], gallows=r["gallows"], length=round(L(r), 3),
                              angle=r["stroke"]["angle"], end_form=r["stroke"]["end_form"], clipped=r["stroke"]["clipped"],
                              hit=bool(S.is_hit(r["stroke"]["xr"], r["g2"])), landing=S.landing(S.view(r), r["stroke"]["xr"]),
                              endpoint_minus_g2_start_px=round(r["stroke"]["xr"] - r["g2"][0], 1), g2_width_px=round(r["g2"][1] - r["g2"][0], 1))
                         for r in U]
    # ---- hand-labelled validation case: f20v paragraph 1 ----
    v = next((r for r in recs if r["line_id"] == "f20v:1"), None)
    if v is not None and v.get("stroke"):
        st = v["stroke"]
        runs = [b for b in v["blobs"]]
        out["validation_f20v_p1"] = dict(
            tier=v["tier"], in_primary_set=bool(v in U), endpoint_x_crop=st["xr"], endpoint_x_page_deskewed=st["xr"] + v["geo"]["c0"],
            length_line_heights=L(v), end_form=st["end_form"], floating=st["floating"], words=v["words"][:4], blobs=runs[:6],
            landing=S.landing(S.view(v), st["xr"]) if v.get("glyphs") and "g2" in v else None)
    (C.RESULTS / "primary.json").write_text(json.dumps(out, indent=1))
    show = {k: out[k] for k in ("funnel", "all", "extended", "unclipped", "unclipped_extended", "verdict", "deciding_set",
                                "exploratory_any_following_word_first_glyph", "post_hoc_word_boundary_zone", "by_group", "validation_f20v_p1") if k in out}
    print(json.dumps(show, indent=1))
    for k, v in out["sensitivity"].items():
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items() if a in ("n", "hits", "hit_rate", "null_a_rate", "p_a", "null_b_rate", "p_b", "verdict")})


if __name__ == "__main__":
    main()
