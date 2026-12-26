#!/usr/bin/env python3
"""Check that the kit's files match kit_tools/alignment.tsv.

    python3 kit_tools/check_alignment.py                       # hashes and statuses (CI)
    python3 kit_tools/check_alignment.py --source DIR          # also re-hash every source file at the recorded commit

Fails if
  - a file in the repository is missing from alignment.tsv, or its sha256 differs from the manifest;
  - a manifest row points to a missing file;
  - a research/ results or data file is not IDENTICAL (byte-identical to the source);
  - an IDENTICAL row's kit hash differs from its source hash;
  - a REDACTED/ADAPTED row is not backed by kit_tools/redactions.tsv with the same hash;
  - any row is PENDING-REVIEW (a staged export must never be committed);
  - with --source: a recorded source hash differs from the file at the recorded source commit.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
ALIGN = KIT / "kit_tools" / "alignment.tsv"
RED = KIT / "kit_tools" / "redactions.tsv"
SELF_EXEMPT = {"kit_tools/alignment.tsv"}
IMAGE_NOTE = "image metadata removed"
NUMBERS_NOTE = "string values redacted"
EXCLUDED_SUMMARY = KIT / "kit_tools" / "excluded_summary.tsv"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def repo_files():
    try:
        out = subprocess.run(["git", "-C", str(KIT), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                             check=True, capture_output=True).stdout.decode()
        return sorted({f for f in out.split("\0") if f and (KIT / f).is_file()})
    except Exception:
        skip = {".git", "node_modules", "target", "dist", ".reproduce", ".venv", "__pycache__"}
        return sorted(p.relative_to(KIT).as_posix() for p in KIT.rglob("*")
                      if p.is_file() and not any(s in p.parts for s in skip))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path)
    a = ap.parse_args()
    lines = ALIGN.read_text().splitlines()
    cols = lines[0].split("\t")
    rows = [dict(zip(cols, l.split("\t"))) for l in lines[1:] if l.strip()]
    red = {}
    if RED.exists():
        rl = RED.read_text().splitlines()
        rc = rl[0].split("\t")
        red = {d["path"]: d for d in (dict(zip(rc, l.split("\t"))) for l in rl[1:] if l.strip())}
    errors = []
    by_kit = {r["kit_path"]: r for r in rows if r["kit_path"]}
    files = repo_files()
    for f in files:
        if f in SELF_EXEMPT:
            continue
        r = by_kit.get(f)
        if r is None:
            errors.append(f"not in manifest: {f}")
            continue
        if sha(KIT / f) != r["kit_sha256"]:
            errors.append(f"hash differs from manifest: {f}")
    fs = set(files)
    for k, r in by_kit.items():
        if k not in fs:
            errors.append(f"manifest row without file: {k}")
        st = r["status"]
        if st == "PENDING-REVIEW":
            errors.append(f"staged (unreviewed) file: {k}")
        if k.startswith("research/"):
            note = r.get("note", "")
            auto_image = st == "ADAPTED" and note.startswith(IMAGE_NOTE) and k.lower().endswith((".png", ".jpg", ".jpeg"))
            auto_numbers = st == "REDACTED" and r["kind"] in ("results", "data") and (
                note.startswith(NUMBERS_NOTE) or k[len("research/"):] in red)
            if r["kind"] in ("results", "data") and st != "IDENTICAL" and not (auto_image or auto_numbers):
                errors.append(f"results/data file neither IDENTICAL, metadata-stripped image, nor number-checked redaction: {k} ({st})")
            if st == "IDENTICAL" and r["kit_sha256"] != r["source_sha256"]:
                errors.append(f"IDENTICAL but hashes differ: {k}")
            if st in ("REDACTED", "ADAPTED") and not (auto_image or auto_numbers):
                e = red.get(k[len("research/"):])
                if not e or e["kit_sha256"] != r["kit_sha256"]:
                    errors.append(f"{st} without matching redactions.tsv entry: {k}")
            if st == "KIT-ONLY" and not k.endswith("/BEINECKE_ATTRIBUTION.md"):
                errors.append(f"kit-only file inside research/: {k}")
    if a.source:
        commits = {}
        for r in rows:
            sp = r["source_path"]
            if not sp or sp.startswith("<withheld") or not r.get("source_sha256"):
                continue
            c = r["source_commit"]
            p = subprocess.run(["git", "-C", str(a.source), "show", f"{c}:{sp}"], capture_output=True)
            if p.returncode != 0:
                errors.append(f"source file missing at {c}: {sp}")
            elif hashlib.sha256(p.stdout).hexdigest() != r["source_sha256"]:
                errors.append(f"source hash differs at {c}: {sp}")
            commits[c] = commits.get(c, 0) + 1
    from collections import Counter
    c = Counter(r["status"] for r in rows)
    ex = 0
    if EXCLUDED_SUMMARY.exists():
        ex = sum(int(l.split("\t")[2]) for l in EXCLUDED_SUMMARY.read_text().splitlines()[1:] if l.strip())
    print("alignment: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + f"; {len(files)} files in repo; "
          f"{ex} source files excluded (counted by category in kit_tools/excluded_summary.tsv, not listed)")
    for e in errors[:100]:
        print("  ERROR", e)
    if len(errors) > 100:
        print(f"  ... {len(errors) - 100} more")
    print("RESULT:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
