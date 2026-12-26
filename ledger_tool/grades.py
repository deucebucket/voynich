"""Durable grades for every Evidence Ledger row (research/docs/ledger/grades.tsv) and the research
questions (research/docs/ledger/research_questions.tsv). Both are plain TSV files, so every change is
reviewable.

grades.tsv columns:
  row_id  round_key  grade  null_strength  null_basis  rationale  source  graded_by  scope
- grade: Holds | Partial Support | Not interpretable
- null_strength: STRONG | WEAK | MIXED | N/A   (MIXED: the basis gives each arm)
- graded_by: "curated" (a human grade) or "tools-ledger YYYY-MM-DD" (machine-assigned)
"""
import csv
import re
from pathlib import Path

from . import paths

DOCS = paths.RESEARCH / "docs" / "ledger"
GRADES_PATH = DOCS / "grades.tsv"
RQ_PATH = DOCS / "research_questions.tsv"
GRADES = ("Holds", "Partial Support", "Not interpretable")
NULL_STRENGTHS = ("STRONG", "WEAK", "MIXED", "N/A")
GRADE_COLS = ("row_id", "round_key", "grade", "null_strength", "null_basis", "rationale", "source", "graded_by",
              "scope")
RQ_COLS = ("qid", "question", "why", "area", "source", "tested_by", "how_tested", "result", "grade")


def _read(path, cols):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        rd = csv.DictReader((ln for ln in f if not ln.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE)
        return [{c: (r.get(c) or "").strip() for c in cols} for r in rd]


def load_grades_list(path=GRADES_PATH):
    """grades.tsv records in file order."""
    return [r for r in _read(path, GRADE_COLS) if r["row_id"]]


def load_grades(path=GRADES_PATH):
    """{row_id: record}; the first record of a duplicated row_id wins."""
    out = {}
    for r in load_grades_list(path):
        out.setdefault(r["row_id"], r)
    return out


def load_questions(path=RQ_PATH):
    return [r for r in _read(path, RQ_COLS) if r["qid"]]


def round_labels(text):
    """'R141, R160c; Proposal Z' -> ['141', '160c', 'p-z']"""
    out = []
    for m in re.finditer(r"\bR(\d+[a-zA-Z]?)\b|Proposal\s+([A-Z]{1,3})(?:-(\d))?", text or ""):
        k = m.group(1).lower() if m.group(1) else "p-" + m.group(2).lower() + (m.group(3) or "")
        if k not in out:
            out.append(k)
    return out


def split_keys(text):
    """round_key cell of grades.tsv: '105, 105b' -> ['105', '105b']."""
    return [k.strip().lower() for k in re.split(r"[,;]", text or "") if k.strip()]
