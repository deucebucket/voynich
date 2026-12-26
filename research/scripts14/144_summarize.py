#!/usr/bin/env python3
"""Round 14, step 4: apply the pre-registered criteria to the result files.
Writes results14/verdicts.json and results14/tables.md."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from positional import report as R  # noqa: E402
from positional.common import CONTROLS, save, RESULTS  # noqa: E402
from positional.criteria import Z  # noqa: E402
from positional.positions import LINE_POS, PAR_POS, PARLINE_POS  # noqa: E402
from positional.profile import TABLE_POS, VOYNICH_SUBSETS  # noqa: E402

ALLK = R.KINDS
LP = ["within_line", "within_page"]
C1K = ["within_page", "within_paragraph", "same_line_position"]
METRICS = ["once", "rare", "once_lenadj", "len", "pre", "suf", "js_first", "js_last"]
HEAD = ["position", "n", "metric", "real"] + [f"{R.SHORT[k]} null (z)" for k in ALLK]


def c1(res):
    return {"significant": R.passes(res, "all|P_first|once", C1K),
            "first_word_specific": R.passes(res, "all|P_first|once", ["within_line"]),
            "real": R.real(res, "all|P_first|once"),
            "z": {k: R.z(res, k, "all|P_first|once") for k in ALLK}}


def pc_row(label, res):
    key = "all|P_first|once"
    return [label, f"{R.real(res, key):.3f}"] + [R.fz(R.z(res, k, key)) for k in ALLK] + [
        R.fz(R.z(res, "within_page", "all|P_first|js_first")),
        "yes" if R.passes(res, key, C1K) else "no"]


def dec_cells(d):
    f = d["front"]
    return [d["n_target"], f"{f['real']:.3f}" if d["n_target"] else "n/a",
            R.fz(f["z"]), R.fz(d["del"]["z"]),
            ",".join(sorted(d["enriched_glyphs"])) or "none",
            "n/a" if d.get("excess_removed_strict") is None else f"{d['excess_removed_strict']:.2f}"]


def main():
    prof, names, pc = R.load("profile.json"), R.load("names.json"), R.load("positive_controls.json")
    sb = R.load("start_bound.json")
    V = prof["voynich"]["profile"]
    md, ver = [], {}

    # ---- test 1
    md.append("## T1. Voynich positional profile (voynich_running)\n")
    md.append("Cells: null mean (z). Nulls: line = within_line, page = within_page, par = "
              "within_paragraph, pos = same_line_position. 30 seeds each.\n")
    for title, pos in (("Line scale", LINE_POS), ("Paragraph scale, word order", PAR_POS),
                       ("Paragraph scale, line order, interior words", PARLINE_POS)):
        md.append(f"### {title}\n\n" + R.md_table(HEAD, R.position_rows(V, pos, METRICS)) + "\n")
    ver["C1"] = c1(V)
    ver["C2"] = {f"{p}|{m}": {"pass_high": R.passes(V, f"all|{p}|{m}", LP),
                              "pass_low": R.passes(V, f"all|{p}|{m}", LP, sign=-1),
                              "z": {k: R.z(V, k, f"all|{p}|{m}") for k in LP}}
                 for p in ("L_first_nonpi", "L_last") for m in METRICS}
    ver["C3"] = {f"{p}|{m}": R.passes(V, f"all|{p}|{m}", LP)
                 for p in ("P_first", "L_first_nonpi", "L_last", "PLi_first") for m in ("js_first", "js_last")}
    hits = R.glyph_hits(V, TABLE_POS)
    ver["C3_glyph_hits"] = hits
    md.append("### Single glyphs by position, |z| > 4.8 against within_line and within_page\n\n" + R.md_table(
        ["position", "edge", "glyph", "share", "page null", "z page", "z line", "z pos"],
        [[h["position"], h["edge"], h["glyph"], f"{h['share']:.3f}", f"{h['page_null']:.3f}",
          R.fz(h["z_page"]), R.fz(h["z_line"]), R.fz(h["z_pos"])] for h in hits]) + "\n")

    subs = [s[0] for s in VOYNICH_SUBSETS]
    md.append("### Splits: once-only share of paragraph-first words (z per null)\n\n" + R.md_table(
        ["split", "n", "real", "z line", "z page", "z par", "z pos"], R.split_rows(V, subs)) + "\n")
    for pos in ("L_first_nonpi", "L_last"):
        md.append(f"### Splits: once-only share, {pos}\n\n" + R.md_table(
            ["split", "n", "real", "z line", "z page", "z par", "z pos"], R.split_rows(V, subs, pos)) + "\n")
    c5 = R.c5_verdict(V, subs)
    ver["C5"] = {"splits": c5, "manuscript_wide": all(v["pass"] for v in c5.values() if v["judged"]),
                 "not_judged": [s for s, v in c5.items() if not v["judged"]],
                 "failed": [s for s, v in c5.items() if v["judged"] and not v["pass"]]}
    M = prof["voynich"]["profile_merged_spaces"]
    ver["C1_merged_spaces"] = c1(M)
    md.append("### Uncertain spaces merged (cross-check for #65)\n\n" + R.md_table(
        HEAD, R.position_rows(M, ["P_first", "L_first_nonpi", "L_last"], ["once", "len", "js_first"])) + "\n")

    lt = prof["voynich"]["line_types_all"]["within_page"]
    md.append("### Line types (voynich_all, within_page null)\n\n" + R.md_table(
        ["line type", "n", "once", "null", "z", "rare", "z", "len", "z"],
        [[k, int(lt[f"{k}|n"]["real"]), f"{lt[f'{k}|once']['real']:.3f}", f"{lt[f'{k}|once']['null_mean']:.3f}",
          R.fz(lt[f"{k}|once"]["z"]), f"{lt[f'{k}|rare']['real']:.3f}", R.fz(lt[f"{k}|rare"]["z"]),
          f"{lt[f'{k}|len']['real']:.2f}", R.fz(lt[f"{k}|len"]["z"])]
         for k in ("paragraph", "label", "circle", "radius")]) + "\n")
    lo = prof["voynich"]["locus_types"]["within_page"]
    md.append("### Locus types in paragraph text (within_page null)\n\n" + R.md_table(
        ["locus", "n", "once", "null", "z", "len", "z"],
        [[k, int(lo[f"{k}|n"]["real"]), f"{lo[f'{k}|once']['real']:.3f}", f"{lo[f'{k}|once']['null_mean']:.3f}",
          R.fz(lo[f"{k}|once"]["z"]), f"{lo[f'{k}|len']['real']:.2f}", R.fz(lo[f"{k}|len"]["z"])]
         for k in ("P0", "P1", "Pb", "Pc", "Pr", "Pt") if f"{k}|once" in lo]) + "\n")
    ee = prof["voynich"]["edge_echo"]
    md.append("### Edge echo between lines, Voynich\n\n" + R.md_table(
        ["statistic", "real", "pos null (z)", "line null (z)"],
        [[k, f"{v['real']:.3f}", f"{v['null_mean']:.3f} ({R.fz(v['z'])})",
          f"{ee['within_line'][k]['null_mean']:.3f} ({R.fz(ee['within_line'][k]['z'])})"]
         for k, v in ee["same_line_position"].items() if "notsame" not in k]) + "\n")

    # ---- controls
    md.append("## Controls: once-only share by position\n")
    rows, c4 = [], {"pseudo_max_abs_z": {}, "natural_P_first_z_page": {}}
    for name in CONTROLS:
        for seg in ("natural", "pseudo"):
            res = prof["controls"][name][seg]
            for pos in ("P_first", "P_last", "L_first_nonpi", "L_middle", "L_last"):
                key = f"all|{pos}|once"
                if R.real(res, key) is None:
                    continue
                rows.append([name, seg, pos, int(R.real(res, f"all|{pos}|n")), f"{R.real(res, key):.3f}"]
                            + [f"{res[k][key]['null_mean']:.3f} ({R.fz(res[k][key]['z'])})" for k in ALLK])
        res = prof["controls"][name]["pseudo"]
        zs = [abs(R.z(res, k, f"all|{p}|once")) for k in LP for p in LINE_POS + PAR_POS + PARLINE_POS
              if R.z(res, k, f"all|{p}|once") is not None]
        c4["pseudo_max_abs_z"][name] = max(zs)
        c4["natural_P_first_z_page"][name] = R.z(prof["controls"][name]["natural"], "within_page", "all|P_first|once")
    c4["negative_control_ok"] = all(v < Z for v in c4["pseudo_max_abs_z"].values())
    c4["reversal"] = sum(v <= 0 for v in c4["natural_P_first_z_page"].values()) >= 3 and ver["C1"]["significant"]
    ver["C4"] = c4
    md.append(R.md_table(["corpus", "seg", "position", "n", "real"] + [f"{R.SHORT[k]} null (z)" for k in ALLK], rows) + "\n")

    # ---- positive controls
    if pc:
        md.append("## Positive controls\n\n### P1 titles and P3 decoration: paragraph-first once-only share\n")
        rows, p1, p3 = [], {}, {}
        for name in CONTROLS:
            for lab, d in pc["titles"][name].items():
                rows.append(pc_row(f"{name} titles {lab}", d["profile"]))
                p1.setdefault(lab, {})[name] = R.passes(d["profile"], "all|P_first|once", C1K)
            for lab, d in pc["decoration"][name].items():
                rows.append(pc_row(f"{name} decoration {lab}", d["profile"]))
                p3.setdefault(lab, {})[name] = (
                    R.passes(d["profile"], "all|P_first|once", C1K)
                    and R.passes(d["profile"], "all|P_first|js_first", LP))
        md.append(R.md_table(["control", "real", "z line", "z page", "z par", "z pos", "z js_first (page)", "C1"], rows) + "\n")
        md.append("### Decoration test N4 on the controls\n")
        rows, n4pc = [], {"titles_negative": {}, "decoration_positive": {}, "plain_negative": {}}
        for name in CONTROLS:
            for lab in ("natural_insert_1.0", "pseudo_replace_1.0"):
                d = pc["titles"][name][lab]["decoration_test"]
                rows.append([f"{name} titles {lab}"] + dec_cells(d))
                n4pc["titles_negative"][f"{name} {lab}"] = not (d["front"]["z"] is not None and d["front"]["z"] > Z)
            for lab, dd in pc["decoration"][name].items():
                d = dd["decoration_test"]
                rows.append([f"{name} decoration {lab}"] + dec_cells(d))
                if lab.endswith("1.0"):
                    n4pc["decoration_positive"][f"{name} {lab}"] = d["front"]["z"] is not None and d["front"]["z"] > Z
            for seg in ("natural", "pseudo"):
                d = names["controls"][name][f"decoration_test_{seg}"]
                rows.append([f"{name} plain {seg}"] + dec_cells(d))
                n4pc["plain_negative"][f"{name} {seg}"] = not (d["front"]["z"] is not None and d["front"]["z"] > Z)
        md.append(R.md_table(["text", "paragraph-first once-only words", "front-edit share", "z front", "z del",
                              "enriched glyphs", "excess removed (strict)"], rows) + "\n")
        ver["P1"] = {"detected_by_rate": {lab: all(v.values()) for lab, v in p1.items()}, "detail": p1,
                     "n4_negative": n4pc["titles_negative"]}
        ver["P3"] = {"detected_by_rate": {lab: all(v.values()) for lab, v in p3.items()}, "detail": p3,
                     "n4_positive": n4pc["decoration_positive"], "plain_text_n4_negative": n4pc["plain_negative"]}

        md.append("### P2 rhyme: ending echo between line-final words (same_line_position null)\n")
        rows, p2 = [], {}
        for name in CONTROLS:
            for seg in ("natural", "pseudo"):
                r = pc["rhyme"][name][seg]["same_line_position"]
                rows.append([name, seg] + [f"{r[f'last2_lag{g}']['real']:.3f} ({R.fz(r[f'last2_lag{g}']['z'])})" for g in (1, 2, 3, 4)])
            nat = prof["controls"][name]["natural"]
            p2[name] = {"a_last_glyph": R.passes(nat, "all|L_last|js_last", LP),
                        "b_echo_lag2_z": pc["rhyme"][name]["natural"]["same_line_position"]["last2_lag2"]["z"]}
        r = ee["same_line_position"]
        rows.append(["voynich_running", "lines"] + [f"{r[f'last2_lag{g}']['real']:.3f} ({R.fz(r[f'last2_lag{g}']['z'])})" for g in (1, 2, 3, 4)])
        md.append(R.md_table(["corpus", "seg", "lag 1", "lag 2", "lag 3", "lag 4"], rows) + "\n")
        ver["P2"] = {"detail": p2,
                     "detected": p2["italian_dante"]["a_last_glyph"] and p2["italian_dante"]["b_echo_lag2_z"] > Z,
                     "prose_fail_b": all(p2[n]["b_echo_lag2_z"] <= Z for n in CONTROLS if n != "italian_dante")}

        md.append("### N2 planted: titles echoed in the paragraph body (probability 0.5)\n")
        rows, n2pc = [], {}
        for name in CONTROLS:
            for lab in ("echo_0.5", "no_titles"):
                e = pc["title_echo"][name][lab]
                rows.append([name, lab, f"{R.real(e, 'echo_par'):.3f}"] + [
                    f"{e[k]['echo_par']['null_mean']:.3f} ({R.fz(e[k]['echo_par']['z'])})"
                    for k in ("within_page", "same_line_position", "pi_swap_section")])
            e = pc["title_echo"][name]["echo_0.5"]
            n2pc[name] = R.passes(e, "echo_par", ["within_page", "same_line_position"])
        md.append(R.md_table(["corpus", "case", "echo_par", "page null (z)", "pos null (z)", "pi_swap null (z)"], rows) + "\n")
        ver["N2_positive_control"] = n2pc

        md.append("### N3 planted labels\n")
        rows, n3pc = [], {}
        for name in CONTROLS:
            for q, d in pc["labels"][name].items():
                rows.append([name, q, f"{d['same']['real']:.3f}", f"{d['same']['null_mean']:.3f}", R.fz(d["same"]["z"]),
                             f"{d['adj']['real']:.3f}", R.fz(d["adj"]["z"])])
                n3pc.setdefault(q, {})[name] = d["same"]["z"]
        md.append(R.md_table(["corpus", "planted q", "same page", "null", "z", "same or adjacent", "z"], rows) + "\n")
        ver["N3_positive_control"] = {q: {"z": v, "all_detected": all(x > Z for x in v.values())} for q, v in n3pc.items()}

    # ---- test 2 on Voynich
    nv = names["voynich"]
    md.append("## T2. Name-likeness, Voynich\n\n### N1 dispersion of rare words\n")
    rows = []
    for k in ("c2_same_page", "c2_adj_page", "c2_same_par", "c2_same_line", "c35_pages"):
        d = nv["dispersion"]
        rows.append(["voynich_running", k, f"{R.real(d, k):.4f}"] + [
            f"{d[kd][k]['null_mean']:.4f} ({R.fz(d[kd][k]['z'])})" for kd in ("global", "within_section", "within_page")])
    for name in CONTROLS:
        for seg in ("pseudo", "natural"):
            d = names["controls"][name][f"dispersion_{seg}"]
            for k in ("c2_same_page", "c35_pages"):
                rows.append([f"{name} {seg}", k, f"{R.real(d, k):.4f}", f"{d['global'][k]['null_mean']:.4f} ({R.fz(d['global'][k]['z'])})", "", ""])
    md.append(R.md_table(["corpus", "statistic", "real", "global null (z)", "within_section null (z)", "within_page null (z)"], rows) + "\n")
    ver["N1"] = {"bursty": R.passes(nv["dispersion"], "c2_same_page", ["within_section"]),
                 "z_within_section": R.z(nv["dispersion"], "within_section", "c2_same_page"),
                 "ratio_to_global_null": {"voynich": nv["dispersion"]["global"]["c2_same_page"]["real"] / nv["dispersion"]["global"]["c2_same_page"]["null_mean"],
                                          **{n: names["controls"][n]["dispersion_pseudo"]["global"]["c2_same_page"]["real"]
                                             / names["controls"][n]["dispersion_pseudo"]["global"]["c2_same_page"]["null_mean"] for n in CONTROLS}}}
    md.append("### N2 headword echo of paragraph-first words\n")
    rows = []
    e = nv["echo_pi"]
    for k in ("echo_par", "echo_page", "echo_adj", "pi_again"):
        rows.append(["voynich_running", k, f"{R.real(e, k):.3f}"] + [
            f"{e[kd][k]['null_mean']:.3f} ({R.fz(e[kd][k]['z'])})" for kd in ("within_page", "same_line_position", "pi_swap_section", "global")])
    for name in CONTROLS:
        e2 = names["controls"][name]["echo_pi_natural"]
        for k in ("echo_par", "echo_page"):
            rows.append([f"{name} natural", k, f"{R.real(e2, k):.3f}"] + [
                f"{e2[kd][k]['null_mean']:.3f} ({R.fz(e2[kd][k]['z'])})" for kd in ("within_page", "same_line_position", "pi_swap_section", "global")])
    md.append(R.md_table(["corpus", "statistic", "real", "page null (z)", "pos null (z)", "pi_swap null (z)", "global null (z)"], rows) + "\n")
    ver["N2"] = {"headword_like": R.passes(e, "echo_par", ["within_page", "same_line_position"])
                 or R.passes(e, "echo_page", ["pi_swap_section"]),
                 "echo_par": {k: R.z(e, k, "echo_par") for k in e}, "echo_page_pi_swap_z": R.z(e, "pi_swap_section", "echo_page")}
    md.append("### N3 labels against text\n")
    rows = []
    for lab, d in nv["labels"].items():
        for k in ("same", "adj", "same_rare", "adj_rare"):
            rows.append([lab, d["label_pages"], k, f"{d[k]['real']:.4f}", f"{d[k]['null_mean']:.4f}", R.fz(d[k]["z"]), d[k]["p_ge"]])
    md.append(R.md_table(["variant", "label pages", "statistic", "real", "null", "z", "p(null >= real)"], rows) + "\n")
    d = nv["labels"]["paragraph_text_within_section"]
    ver["N3"] = {"labels_refer_to_text": d["same"]["z"] > Z and d["adj"]["z"] > Z, "z_same": d["same"]["z"], "z_adj": d["adj"]["z"]}
    md.append("### N4 decoration\n")
    rows = []
    for lab in ("decoration_test", "decoration_test_merged_spaces", "decoration_test_currier_A", "decoration_test_currier_B"):
        d = nv[lab]
        rows.append([lab] + dec_cells(d) + [f"{d['once_pi_raw']:.3f}", f"{d['once_pi_dedecorated_strict']:.3f}",
                                             f"{d['once_pi_dedecorated_generous']:.3f}", f"{d['once_line_first_nonpi']:.3f}",
                                             f"{d['excess_removed_generous']:.2f}"])
    md.append(R.md_table(["text", "paragraph-first once-only words", "front-edit share", "z front", "z del", "enriched glyphs",
                          "excess removed (strict)", "once raw", "once strict", "once generous", "line-first level",
                          "excess removed (generous)"], rows) + "\n")
    d = nv["decoration_test"]
    er = d["excess_removed_strict"]
    ver["N4"] = {"decorated_variants": d["front"]["z"] > Z, "z_front": d["front"]["z"], "z_del": d["del"]["z"],
                 "z_sub": d["sub"]["z"], "z_edit": d["edit"]["z"],
                 "excess_removed_strict": er, "excess_removed_generous": d["excess_removed_generous"],
                 "explained": "explained" if er > 0.8 else ("partly explained" if er >= 0.3 else "not explained"),
                 "residual_C1_after_strict": c1(nv["profile_dedecorated_strict"]),
                 "residual_C1_after_generous": c1(nv["profile_dedecorated_generous"])}
    md.append("Residual after de-decoration (paragraph-first once-only share):\n\n" + R.md_table(
        HEAD, R.position_rows(nv["profile_dedecorated_strict"], ["P_first"], ["once", "len", "js_first"])
        + R.position_rows(nv["profile_dedecorated_generous"], ["P_first"], ["once", "len", "js_first"])) + "\n")
    if sb:
        md.append("### Post hoc: vocabulary bound to paragraph starts\n")
        rows = []
        for lab, d in sb.items():
            for k in ("bound_share", "only_start_n", "multi_start_n"):
                if R.real(d, k) is None:
                    rows.append([lab, k, "n/a", "", "", ""])
                    continue
                rows.append([lab, k, f"{R.real(d, k):.3f}"] + [f"{d[kd][k]['null_mean']:.3f} ({R.fz(d[kd][k]['z'])})"
                                                               for kd in ("within_page", "same_line_position", "within_line")])
        md.append(R.md_table(["text", "statistic", "real", "page null (z)", "pos null (z)", "line null (z)"], rows) + "\n")
        ver["post_hoc_start_bound"] = {lab: {k: {kd: R.z(d, kd, k) for kd in d} for k in ("bound_share", "only_start_n")} for lab, d in sb.items()}

    save("verdicts.json", ver)
    (RESULTS / "tables.md").write_text("# Round 14 tables (generated by scripts14/144_summarize.py)\n\n" + "\n".join(md))
    print("wrote verdicts.json, tables.md")


if __name__ == "__main__":
    main()
