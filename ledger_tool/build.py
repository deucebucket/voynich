"""Assemble the workbook from the kit: Evidence Ledger, Reports & Summaries and the generated sheets."""
import copy
import datetime
import re
from pathlib import Path

import openpyxl
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from . import collect as K
from . import contrib as CT
from . import discover as D
from . import grades as G
from . import mdtext as md
from . import paths
from . import privacy as P
from . import wording as W

TITLE = "Voynich Manuscript: Evidence Ledger (statistical tests against controls)"
GENERATED = "generated (ledger_tool)"
CONTRIBUTED = "contributed (rounds/ round.json)"
CURATED = "curated (base workbook)"
AUTO = "[auto] "
GENERATED_SHEETS = ("Start Here", "Evidence Ledger", "Reports & Summaries", "Numbers", "Controls", "Hypotheses",
                    "Research Questions", "Provenance")
SHEET_ORDER = GENERATED_SHEETS
EV_BASE = ("Round / Test ID", "Type", "Question / Hypothesis Tested", "Audit Grade", "Headline Numbers & Intervals",
           "Controls & Gate Status", "Reproducibility Pointer (Scripts / JSONs)", "Source (report link, or results PR)")
RS_BASE = ("Report / Round ID", "Title / Topic", "Audit Grade / Status", "Plain-English Summary & Key Findings",
           "Headline Numbers & Intervals", "Controls & Gate Results", "Document link (pinned)",
           "Full Run Evidence (Metrics, Tables & Controls)")
EXTRA_COLS = ("Audit Notes", "Row Origin", "Round Key", "Source Path")
EV_GRADE_COLS = ("Null Strength", "Null Strength Basis (power / positive control, cited)", "Graded By",
                 "Grade Rationale (report verdict)", "Scope (controls, hands, transcription)",
                 "Grade Source", "Independent Replication")
EV_TAIL = ("Contributors (GitHub)", "Replicates", "Report link (pinned)")
REPLICATION = "none yet (not independently replicated)"
UNGRADED = "Not graded (auto-added)"
CELL_LIMIT = 30000
ACCESS_NOTE = "Links point to the public repository at the commit or branch named in 'Pinned to'."

INK = "FF181B20"
HEAD_FILL = PatternFill("solid", fgColor="FF1F2A44")
HEAD_FONT = Font(name="Arial", bold=True, color="FFFFFFFF", size=10)
BODY_FONT = Font(name="Arial", size=9, color=INK)
BOLD_FONT = Font(name="Arial", size=9, color=INK, bold=True)
EDGE = Side(style="thin", color="FFD9E3F7")
BORDER = Border(left=EDGE, right=EDGE, top=EDGE, bottom=EDGE)
WRAP = Alignment(wrap_text=True, vertical="top")
BAND = PatternFill("solid", fgColor="FFF9F9FF")


def clean(v, limit=CELL_LIMIT):
    """Cell-safe text: evidence-scoped wording, length capped, never starting with '=' by accident."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return v
    s = str(v)
    if not s.startswith("http"):
        s = W.scope(s)
    if len(s) > limit:
        s = md.trim(s, limit)
    if s.startswith("="):
        s = "'" + s
    return s


def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row, c)
        cell.font = HEAD_FONT
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = BORDER


def write_table(ws, headers, rows, widths, start=1, band=True):
    """Write a header row and data rows (strings starting with '=' are formulas); returns the last row."""
    for c, h in enumerate(headers, 1):
        ws.cell(start, c, h)
    style_header(ws, start, len(headers))
    for i, row in enumerate(rows):
        r = start + 1 + i
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v if (isinstance(v, str) and v.startswith("=")) else clean(v))
            cell.font = BODY_FONT
            cell.alignment = WRAP
            cell.border = BORDER
    last = start + len(rows)
    for c, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = ws.cell(start + 1, 2 if len(headers) > 3 else 1).coordinate
    ws.auto_filter.ref = f"A{start}:{get_column_letter(len(headers))}{max(last, start + 1)}"
    if band and rows:
        ws.conditional_formatting.add(f"A{start + 1}:{get_column_letter(len(headers))}{last}",
                                      FormulaRule(formula=["ISEVEN(ROW())"], fill=BAND))
    return last


def merge_notes(new, extra=()):
    lines = list(extra) + [n if n.startswith(AUTO) else AUTO + n for n in new]
    return "\n".join(dict.fromkeys(lines)) or None


def grade_cells(g, replication):
    """Values for EV_GRADE_COLS from a grades.tsv record (None when the round has no entry)."""
    if g is None:
        return ["not assessed", "no grades.tsv entry", "", "", "", "", replication]
    ns = g["null_strength"] if g["null_strength"] in G.NULL_STRENGTHS else "not assessed"
    by = "curated (human grade)" if g["graded_by"] == "curated" else (g["graded_by"] or "tools-ledger")
    return [ns, g["null_basis"], by, g["rationale"], g["scope"], g["source"], replication]


# ----------------------------------------------------------------------------- Evidence Ledger rows
def _first_report(ctx, keys):
    for k in keys:
        for d in ctx["rounds"].get(k, {}).get("docs", []):
            if d["kind"] == "Report":
                return k, d
    return None, None


def _repro_pointer(info):
    return "; ".join(x for x in [info.get("scripts") and info["scripts"] + "/"] + [d + "/" for d in info["results"]]
                     if x) or "no scripts/results directory"


def _replications(ctx):
    """{round key: [(contributed key, grade text)]} for contributed replications."""
    out = {}
    for ck in ctx["contributed"]:
        rj = ctx["rounds"][ck]["contrib"]
        if CT.kind_label(rj) != "Replication":
            continue
        grade = rj.get("grade") or f"ungraded (proposed: {rj.get('proposed_grade') or 'none'})"
        for k in G.round_labels(str(rj.get("replicates") or "")) or [str(rj.get("replicates") or "").lower()]:
            out.setdefault(k, []).append((ck, grade))
    return out


def project_rows(ctx, grades_list):
    """Evidence Ledger rows for the research tree: one per grades.tsv record, plus ungraded report rounds."""
    ref = ctx["ref"]
    reps = _replications(ctx)
    rows, covered = [], set()
    for idx, g in enumerate(grades_list):
        keys = G.split_keys(g["round_key"])
        covered.update(keys)
        rk, doc = _first_report(ctx, keys)
        info = ctx["rounds"].get(rk) if rk else None
        notes = []
        if info is None:
            fallback = "research/" + g["source"] if g["source"] and (ctx["root"] / "research" / g["source"]).is_file() else ""
            question = "Round test " + g["row_id"]
            verdict, ctrl, src, link = "", "No report found for this row", fallback, paths.blob(ref, fallback) if fallback else ""
            repro = "; ".join(sorted({d + "/" for k in keys for d in ctx["rounds"].get(k, {}).get("results", [])})) \
                or "no scripts/results directory"
            notes.append("no REPORT file for this row's round key in the kit; text comes from grades.tsv only")
        else:
            text = info["report_text"]
            question = md.title(text) or g["row_id"]
            verdict = md.trim(md.plain(md.summary(text)[1]), 2500)
            sent = K.controls_for(ctx, rk)[1]
            outc = K.controls_for(ctx, rk)[2]
            ctrl = f"Positive control ({outc}): {sent}" if sent else "No positive-control sentence found in the report"
            repro = _repro_pointer(info)
            src, link = doc["path"], paths.blob(ref, doc["path"])
        if g["rationale"].startswith("CONFLICT"):
            notes.append("report vs recorded grade: " + g["rationale"])
        grade = g["grade"] if g["grade"] in G.GRADES else UNGRADED
        mine = [x for k in keys for x in reps.get(k, [])]
        repl = (f"{len(mine)} contributed replication(s): " + "; ".join(f"{c} ({gr})" for c, gr in mine)) if mine \
            else REPLICATION
        rows.append({"keys": keys, "idx": idx, "ident": g["row_id"], "grade": grade, "ns": g["null_strength"],
                     "cells": [g["row_id"], "Project round", question, grade, verdict, ctrl, repro, link,
                               merge_notes(notes), GENERATED, ", ".join(keys), src] + grade_cells(g, repl)
                     + ["", "", link]})
    for rk in ctx["order"]:
        info = ctx["rounds"][rk]
        if info["contrib"] or rk in covered:
            continue
        reps_d = [d for d in info["docs"] if d["kind"] == "Report"]
        if not reps_d:
            continue
        summ, sent, outc, _n = K.controls_for(ctx, rk)
        ident = D.display_round(rk)
        link = paths.blob(ref, reps_d[0]["path"])
        mine = reps.get(rk, [])
        repl = (f"{len(mine)} contributed replication(s): " + "; ".join(f"{c} ({gr})" for c, gr in mine)) if mine \
            else REPLICATION
        rows.append({"keys": [rk], "idx": 100000, "ident": ident, "grade": UNGRADED, "ns": "not assessed",
                     "cells": [ident, "Project round", md.title(info["report_text"]) or ident, UNGRADED,
                               md.trim(md.plain(md.summary(info["report_text"])[1]), 2500),
                               (f"Positive control ({outc}): {sent}" if sent else
                                "No positive-control sentence found in the report"),
                               _repro_pointer(info), link,
                               merge_notes([f"no entry for '{ident}' in research/docs/ledger/grades.tsv; add one"]),
                               GENERATED, rk, reps_d[0]["path"]] + grade_cells(None, repl) + ["", "", link]})
    return rows


def contributed_rows(ctx):
    rows = []
    ref = ctx["ref"]
    for ck in ctx["contributed"]:
        info = ctx["rounds"][ck]
        rj = info["contrib"]
        kind = CT.kind_label(rj)
        grade, ns, basis, by, rationale, scope = CT.grade_cells(rj)
        rep = next((d for d in info["docs"] if d["kind"] == "Report"), None)
        summ = md.trim(md.plain(md.summary(info["report_text"])[1]), 1500) if info["report_text"] else ""
        verdict = rj.get("verdict") or ((rj.get("verdict_token") or "") + (": " + summ if summ else ""))
        summ_c, sent, outc, _ = K.controls_for(ctx, ck)
        ctrl = f"Positive control ({outc}): {sent}" if sent else (
            rj.get("null_basis") or "No positive-control sentence found in the report")
        repro = _repro_pointer(info)
        cmds = (rj.get("reproduce") or {}).get("commands") or []
        if cmds:
            repro += "; run: " + " && ".join(cmds)
        notes = [] if rep else ["no REPORT.md in this round directory"]
        if not rj.get("grade"):
            notes.append("no maintainer grade in round.json; shown as ungraded")
        link = paths.blob(ref, rep["path"]) if rep else ""
        replicates = str(rj.get("replicates") or "")
        repl = f"replicates {replicates}" if kind == "Replication" else "n/a (contributed round)"
        rows.append({"keys": [ck], "idx": 0, "ident": ck, "grade": grade, "ns": ns,
                     "cells": [ck, kind, rj["question"], grade, verdict, ctrl, repro, rj["results_pr"],
                               merge_notes(notes), CONTRIBUTED, ck, rep["path"] if rep else f"rounds/{ck}/round.json",
                               ns, basis, by, rationale, scope, rj["results_pr"], repl,
                               ", ".join(str(c).lstrip("@") for c in rj["contributors"]), replicates, link]})
    return rows


def summary_block(ws, last):
    """Counts over all rows plus counts by null strength (formulas, so a manual edit stays consistent)."""
    ws.cell(1, 1, TITLE)
    ws.cell(2, 1, "Graded findings (project rounds, contributed rounds and replications), controls, reproducibility "
                  "pointers and source documents. Each row is a test result against stated controls, not a decipherment.")
    for c, h in enumerate(("Grade", "Rows", "Share", "Meaning"), 1):
        ws.cell(4, c, h)
    for rr_, g in ((5, "Holds"), (6, "Partial Support"), (7, "Not interpretable")):
        ws.cell(rr_, 1, g)
        ws.cell(rr_, 2, f'=COUNTIF(D$11:D${last},"{g}")')
        ws.cell(rr_, 3, f"=IF($B$8=0,0,B{rr_}/$B$8)")
        ws.cell(rr_, 3).number_format = "0.0%"
    ws.cell(8, 1, "Graded rows")
    ws.cell(8, 2, "=SUM(B5:B7)")
    ws.cell(8, 4, "All rows with one of the three grades (grades.tsv records and maintainer-graded contributed "
                  "rounds). 'Holds' means it passed this project's preregistered gates, not that it is "
                  "independently replicated.")
    ws.cell(9, 1, "Machine-graded rows (ledger_tool)")
    ws.cell(9, 2, f'=COUNTIF(O$11:O${last},"tools-ledger*")')
    ws.cell(9, 3, f"=COUNTA(A$11:A${last})-B8")
    ws.cell(9, 4, "Rows graded by the earlier generator from the round's own report verdict and positive-control "
                  "outcome (rationale in column P). Column C counts rows without one of the three grades "
                  "(ungraded contributed rounds, or report rounds with no grades.tsv entry).")
    blk = [("Null Strength", "Count", "Meaning"),
           ("STRONG", f'=COUNTIF(M$11:M${last},"STRONG")',
            "Negative/null result; positive control passed and power >= 80% at the stated effect size"),
           ("WEAK", f'=COUNTIF(M$11:M${last},"WEAK")',
            "Negative/null result with power < 80%, a failed or absent positive control, or no power figure stated"),
           ("MIXED", f'=COUNTIF(M$11:M${last},"MIXED")', "Several nulls of different strength; basis column gives each arm"),
           ("N/A", f'=COUNTIF(M$11:M${last},"N/A")', "Positive finding (the claim is an effect, not a null)"),
           ("Total", "=SUM(J5:J8)", "Rows with a null-strength assessment")]
    for i, (a, b, c) in enumerate(blk):
        for col, v in ((9, a), (10, b), (11, c)):
            ws.cell(4 + i, col, v)
    for r in range(4, 10):
        for c in range(1, 12):
            cell = ws.cell(r, c)
            if cell.value is not None:
                cell.font = BOLD_FONT if (r == 4 or c in (1, 9)) else BODY_FONT
                cell.alignment = WRAP
    ws.cell(1, 1).font = Font(name="Arial", size=14, bold=True, color="FF1F2A44")
    ws.cell(2, 1).font = Font(name="Arial", size=9, italic=True, color=INK)


def evidence_sheet(wb, rows, base_rows, heads):
    ws = wb.create_sheet("Evidence Ledger")
    data = [r["cells"] for r in rows] + base_rows
    # header row is row 10; the summary block sits above it
    for c, h in enumerate(heads, 1):
        ws.cell(10, c, h)
    style_header(ws, 10, len(heads))
    for i, row in enumerate(data):
        for c, v in enumerate(row, 1):
            cell = ws.cell(11 + i, c, clean(v))
            cell.font = BODY_FONT
            cell.alignment = WRAP
            cell.border = BORDER
    last = 10 + len(data)
    widths = [24, 16, 44, 18, 50, 40, 36, 44, 40, 22, 10, 40, 11, 40, 20, 50, 30, 30, 30, 24, 14, 44]
    for c, w in enumerate(widths[:len(heads)], 1):
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "B11"
    ws.auto_filter.ref = f"A10:{get_column_letter(len(heads))}{max(last, 11)}"
    summary_block(ws, max(last, 11))
    for g, color in (("Holds", "FFE6F4E9"), ("Partial Support", "FFFFF4D6"), ("Not interpretable", "FFFBE7E6")):
        ws.conditional_formatting.add(f"D11:D{max(last, 11)}", CellIsRule(operator="equal", formula=[f'"{g}"'],
                                                                           fill=PatternFill("solid", fgColor=color)))
    return last - 10


# ----------------------------------------------------------------------------- Reports & Summaries
def report_grade(ctx, rk):
    """Grade cell for a document row: the Evidence Ledger grade(s) for the same round."""
    rows = ctx.get("_ev_grades", {}).get(rk, [])
    gs = sorted({g for _i, g, _n in rows if g in G.GRADES})
    if len(gs) == 1:
        return gs[0] + (f" (Evidence Ledger {rows[0][0]})" if len(rows) == 1 else
                        f" (all {len(rows)} Evidence Ledger rows for this round)")
    if gs:
        return "Mixed by test: " + "; ".join(f"{i}: {g}" for i, g, _n in rows if g in G.GRADES)
    ungraded = [g for _i, g, _n in rows]
    if ungraded and ungraded[0].startswith("Ungraded"):
        return ungraded[0]
    return "No graded test row (see Evidence Ledger)"


def reports_rows(ctx):
    ref = ctx["ref"]
    out = []
    for d in ctx["docs"]:
        rk = d["round"]
        info = ctx["rounds"][rk]
        text = ctx["texts"][d["path"]]
        how, summ = md.summary(text)
        rj = info["contrib"]
        if d["kind"] == "Report":
            grade = report_grade(ctx, rk)
            sent = K.controls_for(ctx, rk)[1] if info["report_text"] else ""
            headline = (rj.get("verdict") or rj.get("verdict_token") or "") if rj else ""
        else:
            grade = d["kind"] + " (written before the run)"
            sent, headline = "", ""
        evidence = "; ".join([f"{rd}/ ({sum(1 for f in ctx['files'] if f.startswith(rd + '/'))} files)"
                              for rd in info["results"]] + ([info["scripts"] + "/"] if info["scripts"] else []))
        files_n = sum(1 for f in ctx["files"] for rd in info["results"] if f.startswith(rd + "/"))
        ident = f"{D.display_round(rk)} {'' if d['kind'] == 'Report' else d['kind'].lower() + ' '}({d['name']})"
        notes = [] if files_n or d["kind"] != "Report" else ["no results directory found for this round"]
        summ_txt = (md.trim(md.plain(summ), 1500) + f"  [extract: {how.replace(chr(39), '')}]") if summ else ""
        origin = CONTRIBUTED if rj else GENERATED
        out.append(([ident, md.title(text) or d["name"], grade, summ_txt, md.trim(headline, 2000), md.trim(sent, 600),
                     paths.blob(ref, d["path"]), evidence or "none found", merge_notes(notes), origin, rk, d["path"]],
                    rk, {"Report": 0, "Preregistration": 1, "Addendum": 2}[d["kind"]]))
    out.sort(key=lambda x: (D.order_key(x[1]), x[2], x[0][11]))
    return [r for r, _k, _o in out]


# ----------------------------------------------------------------------------- base workbook (optional)
def read_base(base_path):
    """(curated Evidence Ledger rows as dicts, curated Reports rows as dicts, other sheets {name: rows}) from a
    maintainer-supplied workbook. Nothing from it is trusted: every cell still goes through the privacy check."""
    wb = openpyxl.load_workbook(base_path)

    def table(name, first):
        if name not in wb.sheetnames:
            return []
        ws = wb[name]
        hdr = next((r for r in range(1, min(ws.max_row, 40) + 1)
                    if str(ws.cell(r, 1).value or "").strip() == first), None)
        if hdr is None:
            return []
        heads = []
        for c in range(1, ws.max_column + 1):
            v = ws.cell(hdr, c).value
            if v in (None, ""):
                break
            heads.append(str(v).strip())
        rows = []
        for r in range(hdr + 1, ws.max_row + 1):
            vals = [ws.cell(r, c).value for c in range(1, len(heads) + 1)]
            if any(v not in (None, "") for v in vals):
                rows.append(dict(zip(heads, vals)))
        return [r for r in rows if str(r.get("Row Origin") or "").startswith("curated")]

    ev = table("Evidence Ledger", "Round / Test ID")
    rs = table("Reports & Summaries", "Report / Round ID")
    other = {ws.title: [list(r) for r in ws.iter_rows(values_only=True)]
             for ws in wb.worksheets if ws.title not in GENERATED_SHEETS}
    return ev, rs, other


# ----------------------------------------------------------------------------- generated sheets
def numbers_sheet(wb, numbers):
    ws = wb.create_sheet("Numbers")
    headers = ["Row ID", "Round", "Statistic (results file : JSON path)", "Observed", "Null mean", "Null sd",
               "n seeds / null draws", "z = (obs - mean) / sd  [formula]", "Ratio obs / mean  [formula]",
               "Threshold |z|", "Threshold source", "Pass/Fail: |z| >= threshold  [formula]",
               "Seeds >= 30  [formula]", "Reported z (as written)", "Reported decimals",
               "Tolerance  [formula]", "Check: formula z vs reported  [formula]", "z stored in JSON", "p_holm stored",
               "Report text around the number (excerpt; public wording rules applied)", "Stated in", "Extraction method",
               "Results file", "JSON path", "Testable from sheet"]
    rows = []
    for n, (rk, mt, rec, method, thr, thr_src) in enumerate(numbers, 1):
        r = n + 1
        t = thr if thr is not None else 1.96
        tsrc = (f"preregistration: {thr_src}" if thr is not None else
                f"default 1.96 (two-sided 5%), not from the preregistration ({thr_src}); replace if the prereg says otherwise")
        if rec:
            stat = f"{rec['file']} : {rec['path']}"
            obs, mean, sd, ns = rec["obs"], rec["mean"], rec["sd"], rec["n"]
            zs, ph, rf, jp = rec["z_stored"], rec["p_holm"], rec["file"], rec["path"]
        else:
            stat, obs, mean, sd, ns, zs, ph, rf, jp = "(not found in results JSON)", None, None, None, None, None, None, None, None
        rows.append([f"N{n:04d}", D.display_round(rk), stat, obs, mean, sd, ns,
                     f'=IF(OR(D{r}="",E{r}="",F{r}="",F{r}=0),"",(D{r}-E{r})/F{r})',
                     f'=IF(OR(D{r}="",E{r}="",E{r}=0),"",D{r}/E{r})',
                     t, tsrc,
                     f'=IF(H{r}="","",IF(ABS(H{r})>=J{r},"PASS","FAIL"))',
                     f'=IF(G{r}="","n not stored",IF(G{r}>=30,"YES","NO"))',
                     mt["value"], mt["decimals"], f"=0.5*10^(-O{r})+0.000000001",
                     f'=IF(OR(H{r}="",N{r}=""),"",IF(ABS(H{r}-N{r})<=P{r},"MATCH","MISMATCH"))',
                     zs, ph, md.trim(mt["context"], 400), mt["source"], method, rf, jp,
                     "YES" if rec else "NO"])
    last = write_table(ws, headers, rows, [8, 11, 42, 12, 12, 12, 10, 14, 12, 9, 34, 12, 11, 11, 9, 10, 14, 11, 10,
                                           50, 30, 40, 30, 36, 10])
    for row in ws.iter_rows(min_row=2, max_row=last, min_col=4, max_col=9):
        for c in row:
            c.number_format = "0.000000"
    ws.conditional_formatting.add(f"Q2:Q{last}", CellIsRule(operator="equal", formula=['"MISMATCH"'],
                                                            fill=PatternFill("solid", fgColor="FFFBE7E6")))
    ws.conditional_formatting.add(f"Q2:Q{last}", CellIsRule(operator="equal", formula=['"MATCH"'],
                                                            fill=PatternFill("solid", fgColor="FFE6F4E9")))
    return len(rows)


def controls_sheet(wb, ctx):
    ws = wb.create_sheet("Controls")
    headers = ["Round", "Title", "Bede (Latin)", "Dante (Italian)", "Encrypted Latin", "Timm-style generated",
               "Shuffled Voynich", "Positive-control keys in results JSON", "Positive control: report sentence (as written)",
               "Positive control outcome (word in that sentence)", "Results directories", "Method"]
    rows = []
    for rk in ctx["order"]:
        info = ctx["rounds"][rk]
        if not any(d["kind"] == "Report" for d in info["docs"]) and not info["results"]:
            continue
        summ, sent, outc, nfiles = K.controls_for(ctx, rk)
        title = md.title(info["report_text"]) or (info["contrib"] or {}).get("title", "")
        rows.append([D.display_round(rk), md.trim(title, 200), summ["bede"][0], summ["dante"][0], summ["enc"][0],
                     summ["timm"][0], summ["shuf"][0], summ["pos_keys"][0], sent, outc,
                     ", ".join(d + "/" for d in info["results"]) or "none",
                     f"Keys and short string values of {nfiles} results JSON files searched for each control name; "
                     "'mentioned in report' means the report names it but no results key does. A control can be "
                     "absent because the test does not use text controls (image or ink tests)."])
    write_table(ws, headers, rows, [10, 36, 30, 30, 26, 26, 26, 30, 60, 14, 26, 50])
    return len(rows)


def hypotheses_sheet(wb, sb):
    ws = wb.create_sheet("Hypotheses")
    headers = ["Contender ID", "Contender", "Family", "Standing", "Best gate", "G1", "G2", "G3", "G4", "G5",
               "Verdict (registry)", "Evidence files", "Rounds referenced", "Registry file"]
    rows = []
    items = sb.load_registry() if sb else []
    for c in sorted(items, key=lambda c: (["consistent", "rejected", "blind", "untested"].index(sb.classify(c)), c["id"])):
        ev = " ".join(c["gates"][g]["evidence"] for g in c["gates"])
        rows.append([c["id"], c["title"], c["family"], sb.classify(c), sb.best_gate(c)[1]] +
                    [c["gates"][g]["status"] for g in ("G1", "G2", "G3", "G4", "G5")] +
                    [c.get("verdict", ""), ", ".join("research/" + p for p in sb.evidence_paths(c)),
                     ", ".join("R" + x for x in K.round_refs(ev + " " + c.get("verdict", ""))),
                     f"research/hypotheses/registry/{c['id']}.yaml"])
    write_table(ws, headers, rows, [26, 50, 18, 12, 14, 10, 10, 10, 10, 10, 60, 40, 24, 36])
    return len(rows)


def questions_sheet(wb, ctx, questions):
    ws = wb.create_sheet("Research Questions")
    headers = ["Question ID", "Research question", "Why it matters / background", "Area", "Source",
               "Tested by (rounds)", "How it was tested", "Result (plain words)", "Verdict / grade", "Null strength"]
    evg = ctx.get("_ev_grades", {})
    rows = []
    for q in questions:
        keys = G.round_labels(q["tested_by"])
        gl, nl = [], []
        for k in keys:
            for ident, g, ns in evg.get(k, []):
                if g in G.GRADES:
                    gl.append(f"{ident}: {g}")
                    nl.append(f"{ident}: {ns}")
        verdict = "; ".join(dict.fromkeys(gl)) or (q["grade"] or ("Not tested yet" if not keys else "No graded row"))
        rows.append([q["qid"], q["question"], q["why"], q["area"], q["source"], q["tested_by"] or "not tested yet",
                     q["how_tested"], q["result"], verdict, "; ".join(dict.fromkeys(nl)) or "N/A (not tested)"])
    write_table(ws, headers, rows, [9, 60, 60, 18, 26, 18, 50, 50, 36, 30])
    return len(rows)


def rerun_command(ctx, info, text):
    code = md.code_block_after(text, r"reproduc|rerun|re-run|how to run|^run\b|commands|^usage")
    if code:
        return md.trim(code, 1200), "report's own reproduce section"
    rj = info.get("contrib")
    cmds = ((rj or {}).get("reproduce") or {}).get("commands")
    if cmds:
        return " && ".join(cmds), "round.json reproduce.commands (run from the round directory)"
    sd = info["scripts"]
    if not sd:
        return "", "no scripts directory"
    depth = sd.count("/") + 1
    tops = sorted(f for f in ctx["files"] if f.startswith(sd + "/") and f.count("/") == depth)
    base = lambda f: f.rsplit("/", 1)[-1]
    sh = [f for f in tops if re.search(r"run_all\.sh$|run\.sh$", f)]
    if sh:
        return f"bash {sh[0]}", "run script in the scripts directory"
    py = [f for f in tops if f.endswith(".py") and re.match(r"\d", base(f))]
    if not py:
        py = [f for f in tops if f.endswith(".py") and not base(f).startswith(("lib", "common", "_", "test", "kit_"))]
    if not py:
        return "", "no runnable script found"
    cmd = " && ".join(f"python3 {f}" for f in py[:8]) + (f"  (+{len(py) - 8} more scripts)" if len(py) > 8 else "")
    return cmd, "derived: numbered scripts in file order (check the report for the exact sequence)"


def provenance_sheet(wb, ctx):
    ws = wb.create_sheet("Provenance")
    ref = ctx["ref"]
    headers = ["Document", "Round", "Type", "Source report path", "Scripts directory", "Results directories",
               "Results JSON files", "Pinned to", "Rerun command", "Rerun command source",
               "GitHub URL (document, pinned)", "GitHub URL (scripts, pinned)", "Access note"]
    rows = []
    for d in ctx["docs"]:
        info = ctx["rounds"][d["round"]]
        njson = sum(1 for f in ctx["files"] for rd in info["results"] if f.startswith(rd + "/") and f.endswith(".json"))
        cmd, how = rerun_command(ctx, info, ctx["texts"][d["path"]]) if d["kind"] == "Report" else ("", "preregistration")
        rows.append([d["name"], D.display_round(d["round"]), d["kind"], d["path"], info["scripts"] or "",
                     ", ".join(rd + "/" for rd in info["results"]), njson, ref[:12] if ref != "main" else "main",
                     cmd, how, paths.blob(ref, d["path"]),
                     paths.tree(ref, info["scripts"]) if info["scripts"] else "", ACCESS_NOTE])
    write_table(ws, headers, rows, [36, 10, 14, 44, 24, 28, 10, 14, 60, 30, 60, 50, 40])
    return len(rows)


def start_here(wb, ctx, regenerated, have_base):
    ws = wb.create_sheet("Start Here", 0)
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 110
    ref = ctx["ref"]
    ref_text = ref if ref == "main" else f"{ref} (commit)"
    lines = [
        ("title", TITLE, None),
        ("sub", "One workbook that holds every tested claim, every report, the headline numbers with live "
                "formulas, the controls and the research questions. Built from the public reproduction kit by "
                "python3 -m ledger_tool build.", None),
        ("kv", "Read this first", "Nothing in this ledger is a decipherment or a solution. Each row reports a test "
                                  "result against stated controls; 'Holds' means it passed this project's "
                                  "preregistered gates, not that it is independently replicated."),
        ("kv", "Independent replication", "Project rounds were all run by one project. The column 'Independent "
                                          "Replication' in the Evidence Ledger lists contributed replications "
                                          "(rows of type Replication, rounds/c<NNN>/) next to the round they replicate."),
        ("kv", "Grades and null strength", "Every graded Evidence Ledger row has one grade: Holds (passed all "
                                           "preregistered controls and gates), Partial Support (directional, limited "
                                           "by power or scope) or Not interpretable (instrument or positive control "
                                           "failed, or signal not separable from noise). Every negative result also "
                                           "has a null strength: STRONG (positive control passed and power >= 80% at "
                                           "the stated effect), WEAK (lower power, or no working positive control, or "
                                           "no power figure) or MIXED (arms differ); N/A for positive findings. A WEAK "
                                           "null is an absence of evidence, not evidence of absence. Grades marked "
                                           "'curated' are human; 'tools-ledger' grades were assigned from each "
                                           "report's own verdict. Both are stored in research/docs/ledger/grades.tsv."),
        ("kv", "Contributed rounds", "Rows of type Contributed round or Replication come from rounds/c<NNN>/round.json. "
                                     "Their source is the results pull request; contributors are GitHub handles. A "
                                     "round without a maintainer grade shows 'Ungraded (proposed: ...)' until a "
                                     "maintainer sets 'grade' in round.json."),
        ("kv", "Curated rows not in this build", ("Rows of the live sheet that were curated by hand are included "
                                                  "from the base workbook that was passed with --base."
                                                  if have_base else
                                                  "This workbook was generated from the repository alone. The hand-curated "
                                                  "rows, summary sheets and notes of the live Google Sheet are not available "
                                                  "in the kit, so they are not in this file; every row here is "
                                                  "generated from files in the repository.")),
        ("gap", None, None),
        ("h", "Regeneration", None),
        ("kv", "Last regenerated", regenerated),
        ("kv", "Pinned to", ref_text),
        ("kv", "Rebuild command", "python3 -m ledger_tool build   (run from the kit root)"),
        ("kv", "Repository", paths.GH),
        ("gap", None, None),
        ("h", "What this is", None),
        ("kv", "Project", "A statistical audit of the Voynich manuscript (Beinecke MS 408), run in numbered rounds. "
                          "Each round has a preregistration (the test and its pass rule written before the run), "
                          "scripts, machine-readable results and a report."),
        ("kv", "What it is not", "It is not a decipherment. No word is given a meaning and nothing here is a "
                                 "translation. Results are numbers against controls."),
        ("gap", None, None),
        ("h", "Ground rules every result is held to", None),
        ("kv", "Controls", "Every Voynich number is computed the same way on Bede's Latin, Dante's Italian, a "
                           "substitution-encrypted Latin, a Timm-style generated fake and a token-shuffled Voynich, and "
                           "the controls must behave as expected before any Voynich number is reported."),
        ("kv", "Positive control", "A test must first detect the thing it is meant to exclude (a planted pattern, a "
                                   "known cipher). A test that cannot fail says nothing."),
        ("kv", "Nulls", "Own-shuffle nulls with at least 30 seeds, reported as mean, sd, z and ratio. No saturated metrics."),
        ("kv", "No decipherment claims", "No assigned meanings, no fake translations. Candidates stay 'not certified' "
                                         "until they survive the shuffle control."),
        ("kv", "Wording", "Text is evidence-scoped: overclaiming words are rewritten by "
                          "research/docs/ledger/wording_rules.tsv (for example 'proves' becomes 'supports'). Report "
                          "excerpts pass through the same rules; the reports in the repository are unchanged."),
        ("gap", None, None),
        ("h", "Sheets", None),
        ("sheet", "Evidence Ledger", "One row per tested claim, graded, with null strength, the report verdict behind the "
                                     "grade and its scope; plus one row per contributed round and replication."),
        ("sheet", "Reports & Summaries", "One row per report, preregistration and addendum."),
        ("sheet", "Numbers", "Headline statistics. Observed value, null mean, null sd and seed count come from the "
                             "results files; z, ratio, pass/fail and the check against the reported z are live formulas."),
        ("sheet", "Controls", "Per round: which standard controls appear in its results files, and the report's own "
                              "positive-control sentence."),
        ("sheet", "Hypotheses", "Every contender idea with its gate status (consistent, rejected, blind, untested)."),
        ("sheet", "Research Questions", "Each project hypothesis as a neutral, testable question, with background, "
                                        "how it was tested, the result and the live grade."),
        ("sheet", "Provenance", "Per document: path, scripts, results, rerun command and a link pinned to the commit."),
        ("gap", None, None),
        ("h", "How to audit a row", None),
        ("kv", "1. Find the claim", "Evidence Ledger or Reports & Summaries; note the Round Key and Source Path."),
        ("kv", "2. Check the number", "Numbers sheet, filter Round. Column Q compares the formula z with the z the report "
                                      "states. 'Testable from sheet = NO' means the report states a z that no results "
                                      "file reproduces by the matching rule; read the report text in column T."),
        ("kv", "3. Check the controls", "Controls sheet for the same round."),
        ("kv", "4. Rerun", "Provenance sheet: rerun command and the pinned file links; python3 reproduce.py --round <key>."),
        ("kv", "Audit Notes", "Lines starting with [auto] are written by the generator. They flag; they never change "
                              "the source text."),
        ("kv", "Numbers matching rule", "A results-file record is used only when (obs - mean) / sd, recomputed, rounds to "
                                        "the z the report states and the record's observed value (or obs/mean ratio) "
                                        "is written in the same clause. Nothing is estimated or filled in."),
        ("gap", None, None),
        ("h", "How to cite", None),
        ("kv", "Citation", f"Voynich statistical audit, Evidence Ledger, regenerated {regenerated}, pinned to "
                           f"{ref[:12]} of the repository {paths.GH} (see the Repository row)."),
        ("gap", None, None),
        ("h", "Live counts", None),
        ("kv", "Evidence Ledger rows", "=COUNTA('Evidence Ledger'!A11:A5000)"),
        ("kv", "Contributed rounds / replications", "=COUNTIF('Evidence Ledger'!B11:B5000,\"Contributed round\")&\" contributed, \"&COUNTIF('Evidence Ledger'!B11:B5000,\"Replication\")&\" replications\""),
        ("kv", "Reports & Summaries rows", "=COUNTA('Reports & Summaries'!A2:A5000)"),
        ("kv", "Numbers rows / testable", "=COUNTA(Numbers!A2:A20000)&\" stated z values, \"&COUNTIF(Numbers!Y2:Y20000,\"YES\")&\" reproduced from results files, \"&COUNTIF(Numbers!Q2:Q20000,\"MISMATCH\")&\" mismatches\""),
        ("kv", "Contenders", "=COUNTA(Hypotheses!A2:A2000)&\" total: \"&COUNTIF(Hypotheses!D2:D2000,\"consistent\")&\" consistent, \"&COUNTIF(Hypotheses!D2:D2000,\"rejected\")&\" rejected, \"&COUNTIF(Hypotheses!D2:D2000,\"blind\")&\" blind, \"&COUNTIF(Hypotheses!D2:D2000,\"untested\")&\" untested\""),
        ("kv", "Research questions", "=COUNTA('Research Questions'!A2:A5000)"),
        ("kv", "Grades (all rows)", "=COUNTIF('Evidence Ledger'!D11:D5000,\"Holds\")&\" Holds, \"&COUNTIF('Evidence Ledger'!D11:D5000,\"Partial Support\")&\" Partial Support, \"&COUNTIF('Evidence Ledger'!D11:D5000,\"Not interpretable\")&\" Not interpretable\""),
        ("kv", "Null strength", "=COUNTIF('Evidence Ledger'!M11:M5000,\"STRONG\")&\" STRONG, \"&COUNTIF('Evidence Ledger'!M11:M5000,\"WEAK\")&\" WEAK, \"&COUNTIF('Evidence Ledger'!M11:M5000,\"MIXED\")&\" MIXED, \"&COUNTIF('Evidence Ledger'!M11:M5000,\"N/A\")&\" N/A\""),
    ]
    r = 0
    for kind, a, b in lines:
        r += 1
        if kind == "title":
            ws.cell(r, 1, a).font = Font(name="Arial", size=16, bold=True, color="FF1F2A44")
            ws.row_dimensions[r].height = 30
        elif kind == "sub":
            c = ws.cell(r, 1, a)
            c.font = Font(name="Arial", size=10, italic=True, color=INK)
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
            c.alignment = WRAP
            ws.row_dimensions[r].height = 30
        elif kind == "h":
            ws.cell(r, 1, a)
            ws.cell(r, 2, None)
            style_header(ws, r, 2)
        elif kind in ("kv", "sheet"):
            ca = ws.cell(r, 1, a)
            cb = ws.cell(r, 2, b if (isinstance(b, str) and b.startswith("=")) else clean(b))
            ca.font = BOLD_FONT
            cb.font = BODY_FONT
            for c in (ca, cb):
                c.alignment = WRAP
                c.border = BORDER
    ws.freeze_panes = "A2"


# ----------------------------------------------------------------------------- the build
def build(out_path, ctx, base_path=None, regenerated=None, progress=None, check=True):
    """Build the workbook, run the privacy check on every cell, then save it. Returns (wb, counts)."""
    say = progress or (lambda *_: None)
    regenerated = regenerated or datetime.date.today().isoformat()
    research = Path(ctx["root"]) / "research"
    grades_list = G.load_grades_list(research / "docs" / "ledger" / "grades.tsv")
    grades_by_id = {g["row_id"]: g for g in grades_list}
    questions = G.load_questions(research / "docs" / "ledger" / "research_questions.tsv")
    sb = K.load_scoreboard(research)

    base_ev, base_rs, base_other = ([], [], {})
    if base_path:
        base_ev, base_rs, base_other = read_base(base_path)
        say(f"base workbook: {len(base_ev)} curated Evidence Ledger rows, {len(base_rs)} curated report rows, "
            f"{len(base_other)} other sheet(s)")

    # ---- Evidence Ledger rows
    rows = project_rows(ctx, grades_list) + contributed_rows(ctx)
    base_ids = {str(r.get("Round / Test ID") or "").strip() for r in base_ev}
    rows = [r for r in rows if r["ident"] not in base_ids]
    rows.sort(key=lambda r: (D.order_key(r["keys"][0] if r["keys"] else None), r["idx"], r["ident"]))
    base_rows = []
    for r in base_ev:
        rid = str(r.get("Round / Test ID") or "").strip()
        g = grades_by_id.get(rid)
        first8 = [r.get(h) for h in list(r.keys())[:8]]
        first8 += [None] * (8 - len(first8))
        base_rows.append(first8 + [r.get("Audit Notes"), CURATED, "", r.get("Source Path") or ""]
                         + grade_cells(g, REPLICATION) + ["", "", ""])
    ev_grades = {}
    for r in rows:
        for k in r["keys"]:
            ev_grades.setdefault(k, []).append((r["ident"], r["grade"], r["ns"]))
    ctx["_ev_grades"] = ev_grades

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    heads = list(EV_BASE) + list(EXTRA_COLS) + list(EV_GRADE_COLS) + list(EV_TAIL)
    n_ev = evidence_sheet(wb, rows, base_rows, heads)
    say(f"Evidence Ledger rows: {n_ev}")

    # ---- Reports & Summaries
    rs_rows = reports_rows(ctx)
    rs_heads = list(RS_BASE) + list(EXTRA_COLS)
    rs_ws = wb.create_sheet("Reports & Summaries")
    rs_base = [[r.get(h) for h in list(r.keys())[:8]] + [r.get("Audit Notes"), CURATED, "", r.get("Source Path") or ""]
               for r in base_rs]
    write_table(rs_ws, rs_heads, rs_rows + rs_base, [26, 36, 24, 60, 40, 40, 50, 40, 40, 20, 10, 40])
    say(f"Reports & Summaries rows: {len(rs_rows) + len(rs_base)}")

    # ---- Numbers, controls and the rest
    numbers = []
    for rk in ctx["order"]:
        res, thr, thr_src, _n = K.numbers_for(ctx, rk)
        numbers += [(rk, mt, rec, method, thr, thr_src) for mt, rec, method in res]
    say(f"numbers: {len(numbers)} stated z values, {sum(1 for n in numbers if n[2])} reproduced from JSON")
    counts = {"Evidence Ledger": n_ev, "Reports & Summaries": len(rs_rows) + len(rs_base)}
    counts["Numbers"] = numbers_sheet(wb, numbers)
    counts["Controls"] = controls_sheet(wb, ctx)
    counts["Hypotheses"] = hypotheses_sheet(wb, sb)
    counts["Research Questions"] = questions_sheet(wb, ctx, questions)
    counts["Provenance"] = provenance_sheet(wb, ctx)
    start_here(wb, ctx, regenerated, bool(base_path))
    for name, vals in base_other.items():
        ws = wb.create_sheet(name)
        for r, row in enumerate(vals, 1):
            for c, v in enumerate(row, 1):
                if v not in (None, ""):
                    ws.cell(r, c, clean(v) if isinstance(v, str) and not v.startswith("=") else v)
        counts[name] = len(vals)

    order = [n for n in SHEET_ORDER if n in wb.sheetnames] + [n for n in wb.sheetnames if n not in SHEET_ORDER]
    wb._sheets = [wb[n] for n in order]
    wb.active = 0
    for ws in wb.worksheets:
        ws.sheet_view.tabSelected = ws.title == "Start Here"

    if check:
        P.check_workbook(wb)
    fixed = datetime.datetime.fromisoformat(regenerated + "T00:00:00")
    wb.properties.creator = "ledger_tool"
    wb.properties.lastModifiedBy = "ledger_tool"
    wb.properties.created = fixed
    wb.properties.modified = fixed
    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        wb.save(out_path)
    return wb, counts
