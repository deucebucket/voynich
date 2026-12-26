"""Contributed rounds and replications: rounds/c<NNN>/round.json (schema: rounds/TEMPLATE/round.json)."""
import json
import re
from pathlib import Path

from . import grades as G


class ContribError(ValueError):
    pass


def kind_label(rj):
    if str(rj.get("kind", "")).strip().lower() == "replication" or rj.get("replicates"):
        return "Replication"
    return "Contributed round"


def grade_cells(rj):
    """(grade cell, null strength, basis, graded_by, rationale, scope) for a round.json record.
    A round with no maintainer `grade` is shown as 'Ungraded (proposed: ...)'."""
    if rj.get("grade"):
        grade = rj["grade"]
        gb = str(rj.get("graded_by") or "").strip()
        by = gb if gb.lower().startswith("maintainer") else ("maintainer " + gb).strip()
        rationale = rj.get("grade_rationale") or "Maintainer grade recorded in round.json."
    else:
        prop = rj.get("proposed_grade") or "none"
        grade = f"Ungraded (proposed: {prop})"
        by = "not graded (contributor proposal only)"
        rationale = "Awaiting a maintainer grade (see docs/MAINTAINERS.md, Grading a contributed round)."
    ns = rj.get("null_strength") or "not assessed"
    return grade, ns, rj.get("null_basis") or "", by, rationale, rj.get("scope") or ""


def validate(rj, where):
    errs = []
    for k in ("round", "title", "question", "results_pr", "contributors"):
        if not rj.get(k):
            errs.append(f"missing '{k}'")
    if rj.get("grade") and rj["grade"] not in G.GRADES:
        errs.append(f"grade {rj['grade']!r} is not one of {G.GRADES}")
    if rj.get("proposed_grade") and rj["proposed_grade"] not in G.GRADES:
        errs.append(f"proposed_grade {rj['proposed_grade']!r} is not one of {G.GRADES}")
    if rj.get("null_strength") and rj["null_strength"] not in G.NULL_STRENGTHS:
        errs.append(f"null_strength {rj['null_strength']!r} is not one of {G.NULL_STRENGTHS}")
    if rj.get("round") and not re.fullmatch(r"c\d+", str(rj["round"])):
        errs.append(f"round {rj['round']!r} must look like c001")
    if rj.get("contributors") and not isinstance(rj["contributors"], list):
        errs.append("contributors must be a list of GitHub handles")
    if errs:
        raise ContribError(f"{where}: " + "; ".join(errs))


def load(rounds_root):
    """[(round_key, directory, round.json dict)] for every rounds/c<NNN>/round.json, in key order."""
    out = []
    for d in sorted(Path(rounds_root).glob("c*/round.json")):
        if not re.fullmatch(r"c\d+", d.parent.name):
            continue
        try:
            rj = json.loads(d.read_text(encoding="utf-8"))
        except ValueError as e:
            raise ContribError(f"{d}: not valid JSON ({e})")
        validate(rj, str(d))
        if rj["round"] != d.parent.name:
            raise ContribError(f"{d}: round {rj['round']!r} does not match the directory name {d.parent.name!r}")
        out.append((d.parent.name, d.parent, rj))
    return out
