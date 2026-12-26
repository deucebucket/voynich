#!/usr/bin/env python3
"""Merge reproduce.py JSON reports into kit_tools/repro_status.tsv and a Markdown table.

    python3 kit_tools/repro_table.py --date 2026-11-29 --env "..." report1.json [report2.json ...] > table.md

The TSV (round, verdict, short note) is read by kit_tools/build_index.py for the round cards; the Markdown
table on stdout goes into docs/REPRODUCIBILITY.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
import reproduce  # noqa: E402

TSV = KIT / "kit_tools" / "repro_status.tsv"
ORDER = ["MATCH", "DIFF", "NEEDS-INPUT", "NO-REFERENCE", "NO-OUTPUT", "ERROR", "TIMEOUT", "SKIPPED"]


def short(r):
    note = r.get("error") or ""
    if r.get("note"):
        note = r["note"] + ("; " + note if note else "")
    note = note.replace("\t", " ").replace("\n", " ").replace("|", "/")
    import re
    note = re.sub(r"(?:/[^\s/'\"]+)+?/(\.reproduce/|root/)", r"\1", note)   # absolute run paths -> kit-relative
    note = re.sub(r"(?:/[^\s'\"]+)+/research/", "research/", note)
    return _cut(note, 220)


def _cut(text, n):
    """At most n characters, cut at a word boundary, with an ellipsis when cut."""
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(",;") + " ..."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--override", default=None, help="JSON {round: [verdict, note]} applied after the reports")
    ap.add_argument("reports", nargs="+")
    a = ap.parse_args()
    res = {}
    for p in a.reports:
        for r in json.loads(Path(p).read_text()):
            res[r["round"]] = r
    over = json.loads(Path(a.override).read_text()) if a.override else {}
    conf = reproduce.load_conf().get("rounds", {})
    rows = []
    for k in sorted(res, key=reproduce.natural):
        r = res[k]
        v, note = r["verdict"], short(r)
        err = r.get("error") or ""
        if err.startswith("timeout") and v in ("ERROR", "MATCH", "NO-OUTPUT", "NO-REFERENCE", "DIFF"):
            if v == "DIFF":
                note = "partial outputs at the time limit differ from the complete committed files; " + note
            v = "TIMEOUT"
        if k in over:
            v, note = over[k]
        if v in ("DIFF", "ERROR") and conf.get(k, {}).get("known_issue") and conf[k]["known_issue"][:40] not in note:
            note = conf[k]["known_issue"] + ("; " + note if note else "")
        if v == "DIFF" and not note:
            note = "not yet investigated"
        comp = [x for x in r["files"].values() if x["verdict"] != "NOT-PRODUCED"]
        ex = sum(x["verdict"] == "EXACT" for x in comp)
        tol = sum(x["verdict"] == "MATCH" for x in comp)
        dif = sum(x["verdict"] == "DIFF" for x in comp)
        npd = sum(x["verdict"] == "NOT-PRODUCED" for x in r["files"].values())
        rows.append((k, v, len(comp), ex, tol, dif, npd, r.get("seconds", ""), note))
    counts = {}
    for row in rows:
        counts[row[1]] = counts.get(row[1], 0) + 1
    TSV.write_text(f"# date: {a.date}\nround\tverdict\tnote\n" +
                   "".join(f"{k}\t{v}\t{_cut(note, 160)}\n" for k, v, *_, note in rows))
    print("| Verdict | Rounds |\n|---|---|")
    for v in ORDER + sorted(set(counts) - set(ORDER)):
        if v in counts:
            print(f"| {v} | {counts[v]} |")
    print(f"| **Total** | **{len(rows)}** |\n")
    print("| Round | Verdict | Files compared | Exact / within tol / differ | Not produced | Time (s) | Note |")
    print("|---|---|---|---|---|---|---|")
    for k, v, n, ex, tol, dif, npd, sec, note in rows:
        print(f"| {k} | {v} | {n} | {ex} / {tol} / {dif} | {npd} | {sec} | {note} |")


if __name__ == "__main__":
    main()
