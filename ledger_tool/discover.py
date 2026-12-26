"""Find every round document (report, preregistration, addendum) in the research tree.

Round keys are lower-case strings: '1'..'9', '10', '10b', '100a', 'p-<id>' for the wave proposals, and
'c<NNN>' for contributed rounds (see contrib.py). Paths given to round_of() are relative to research/.
"""
import fnmatch
import os
import re
from pathlib import Path

from . import mdtext as md

DOC_GLOBS = (
    "REPORT*.md", "PREREG*.md", "ADDENDUM*.md",
    "scripts*/REPORT*.md", "scripts*/PREREG*.md", "scripts*/ADDENDUM*.md",
    "docs/wave*/REPORT*.md", "docs/wave*/PREREG*.md",
    "docs/ideas/PREREG*.md",
    "results*/*/PREREG*.md",
)
SKIP_TOP = ("var/", "tools/", "workshop/", "vendor/", "wiki/")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}


def kind_of(name):
    up = name.upper()
    if "ADDENDUM" in up:
        return "Addendum"
    if up.startswith("PREREG"):
        return "Preregistration"
    return "Report"


def round_of(relpath):
    """Round key for a document path (relative to research/), or None. Pure function of the path."""
    p = relpath.replace("\\", "/")
    name = p.rsplit("/", 1)[-1]
    stem = name[:-3] if name.endswith(".md") else name
    if stem == "REPORT":
        return "1"
    m = re.fullmatch(r"REPORT(\d)", stem)
    if m:
        return m.group(1)
    m = re.match(r"(?:REPORT|PREREG|ADDENDUM)_(?:PROPOSAL_)?([A-Z]{1,3}\d?)_", stem)
    if m and not re.match(r"(?:REPORT|PREREG)_(?:IDEAS|WAVE|SWEEP)", stem):
        return "p-" + m.group(1).lower()
    m = re.match(r"(?:REPORT|PREREG|ADDENDUM)(\d+)([A-Za-z]?)(?:_|$)", stem)
    if m:
        return m.group(1) + m.group(2).lower()
    m = re.search(r"(?:^|/)scripts_([a-z0-9]+)/", p)
    if m:
        return "p-" + m.group(1)
    m = re.match(r"results(\d+[a-z]?)/", p)
    if m:
        return m.group(1)
    if "IDEAS_WAVE" in stem:
        w = re.search(r"WAVE(\d+)", stem)
        return f"w-{w.group(1)}-proposals" if w else "w-proposals"
    return None


def order_key(rk):
    """Sort key: numbered rounds numerically, then waves, proposals, contributed rounds, anything else."""
    if rk is None:
        return (9, 0, "")
    m = re.fullmatch(r"(\d+)([a-z]*)(.*)", rk)
    if m:
        return (0, int(m.group(1)), m.group(2) + m.group(3))
    if rk.startswith("w-"):
        return (1, 0, rk)
    if rk.startswith("p-"):
        letters = re.sub(r"\d", "", rk[2:])
        digits = re.sub(r"\D", "", rk[2:]) or "0"
        return (2, 0, f"{len(letters)}{letters}{int(digits):03d}")
    m = re.fullmatch(r"c(\d+)", rk)
    if m:
        return (3, int(m.group(1)), "")
    return (8, 0, rk)


def display_round(rk):
    if rk is None:
        return ""
    if rk.startswith("p-"):
        ident = rk[2:].upper()
        m = re.fullmatch(r"([A-Z]+)(\d+)", ident)
        if m:
            ident = f"{m.group(1)}-{m.group(2)}"
        return f"Proposal {ident}"
    if rk.startswith("w-"):
        return "Wave " + rk.split("-")[1] + " proposals"
    if re.fullmatch(r"c\d+", rk):
        return rk
    return f"R{rk}"


def list_files(root):
    """Every file below root as a sorted list of relative posix paths (no VCS needed)."""
    root = Path(root)
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            out.append(str((Path(dirpath) / f).relative_to(root).as_posix()))
    return sorted(out)


def discover_docs(files):
    """List of dicts {path, round, kind, name} for every research-tree round document, in round order.
    `files` are paths relative to research/."""
    seen, docs = set(), []
    for f in files:
        if f.startswith(SKIP_TOP):
            continue
        if not any(fnmatch.fnmatchcase(f, g) and f.count("/") == g.count("/") for g in DOC_GLOBS):
            continue
        if f in seen:
            continue
        seen.add(f)
        rk = round_of(f)
        if rk is None:
            continue
        docs.append({"path": f, "round": rk, "kind": kind_of(f.rsplit("/", 1)[-1]), "name": f.rsplit("/", 1)[-1]})
    kind_rank = {"Report": 0, "Preregistration": 1, "Addendum": 2}
    docs.sort(key=lambda d: (order_key(d["round"]), kind_rank[d["kind"]], d["path"]))
    return docs


def results_dirs(rk, files):
    """Top-level results directories (relative to research/) that belong to a round key."""
    tops = sorted({f.split("/", 1)[0] for f in files if f.startswith("results") and "/" in f})
    if rk == "1":
        return [d for d in tops if d == "results"]
    base = "results_" + rk[2:] if rk.startswith("p-") else "results" + rk
    return [d for d in tops if d == base or d.startswith(base + "_")]


def scripts_dir(rk, files):
    tops = {f.split("/", 1)[0] for f in files if f.startswith("scripts") and "/" in f}
    if rk == "1":
        name = "scripts"
    elif rk.startswith("p-"):
        name = "scripts_" + rk[2:]
    else:
        name = "scripts" + rk
    if name in tops:
        return name
    m = re.fullmatch(r"(\d+)[a-z]", rk)
    if m and ("scripts" + m.group(1)) in tops:
        return "scripts" + m.group(1)
    return None


def title_of(text):
    return md.title(text)
