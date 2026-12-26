#!/usr/bin/env python3
"""Maintainer check: do any 6-word sequences of the owner's own words survive in the kit?

The owner corpus is built at run time from the private working repository (never stored in the kit):
  * every list entry under keys ending in `_words` (e.g. `owner_words`) in hypotheses/registry/*.yaml;
  * every block quote and quoted span on a line that attributes words to the owner ("verbatim", "his words",
    "<owner>:", "owner rule", "owner request") in Markdown files, and every block quote under a heading that
    contains "verbatim" or "words";
  * block quotes in docs/ideas/ (the idea notes quote the owner; the rest of those notes is agent-written);
  * optionally (--issues) the bodies and titles of issues and comments in the private tracker written by the
    owner's account (needs `gh` access). Agents also post from that account, so this corpus is broad and
    gives many agent-text matches; use it to find candidates, not as a pass/fail gate.
Every text file of the kit is tokenised (lower-case words) and its 6-word shingles are intersected with the
corpus. Shingles made only of very common words are ignored.

    python3 kit_tools/owner_echo_check.py --source <private checkout> [--commit REF] [--issues OWNER/REPO]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "kit_tools"))
import scan_private as SP  # noqa: E402

N = 6
WRX = re.compile(r"[a-z0-9']+")
STOP = set("the a an of in on to for and or but is are was were be by with as at from that this it its not no if "
           "then than so we he his she her they them their there which who what when where i you me my our".split())
ATTR = re.compile(r"(?i)verbatim|his (?:own )?words|owner(?:'s)? (?:rule|request|words|said|asked|wrote|proposed)|"
                  r"the project owner\s*[:(]")


def shingles(text: str):
    w = WRX.findall(text.lower())
    out = set()
    for i in range(len(w) - N + 1):
        g = w[i:i + N]
        if sum(t in STOP for t in g) <= 3:
            out.add(" ".join(g))
    return out


def git_files(source: Path, commit: str, prefix: str):
    out = subprocess.run(["git", "-C", str(source), "ls-tree", "-r", "--name-only", commit, prefix],
                         capture_output=True, text=True).stdout.split()
    return out


def show(source: Path, commit: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(source), "show", f"{commit}:{path}"], capture_output=True).stdout.decode(
        "utf-8", "replace")


def owner_corpus(source: Path, commit: str, issues: str | None):
    texts = []
    for f in git_files(source, commit, "hypotheses/registry"):
        y = show(source, commit, f)
        cur = None
        for ln in y.splitlines():
            m = re.match(r"^([A-Za-z_]+):", ln)
            if m:
                cur = m.group(1)
                continue
            if cur and cur.endswith("_words") and ln.strip().startswith(("-", '"', "'")):
                texts.append(ln)
    for f in git_files(source, commit, "."):
        if not f.endswith(".md") or f.startswith("docs/ledger/"):
            continue
        t = show(source, commit, f)
        ideas = f.startswith("docs/ideas/")
        under = False
        for ln in t.splitlines():
            if ln.startswith("#"):
                under = bool(re.search(r"(?i)verbatim|words", ln))
                continue
            if ATTR.search(ln) or ((under or ideas) and ln.startswith(">")):
                for a_, b_ in re.findall(r'"([^"]{20,})"|“([^”]{20,})”', ln):
                    texts.append(a_ or b_)
                if ln.startswith(">"):
                    texts.append(ln[1:])
    if issues:
        owner = issues.split("/")[0]
        data = subprocess.run(["gh", "issue", "list", "-R", issues, "--state", "all", "--limit", "1000",
                               "--json", "title,body,author,comments"], capture_output=True, text=True).stdout
        for it in json.loads(data or "[]"):
            if (it.get("author") or {}).get("login", "").lower() == owner.lower():
                texts += [it.get("title", ""), it.get("body", "")]
            for c in it.get("comments", []):
                if (c.get("author") or {}).get("login", "").lower() == owner.lower():
                    texts.append(c.get("body", ""))
    corpus = set()
    for t in texts:
        corpus |= shingles(t)
    return corpus


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True, type=Path)
    ap.add_argument("--commit", default=None)
    ap.add_argument("--issues", help="OWNER/REPO of the private tracker (optional; needs gh)")
    a = ap.parse_args()
    commit = a.commit or (KIT / "kit_tools" / "source_commit.txt").read_text().strip()
    corpus = owner_corpus(a.source, commit, a.issues)
    files = subprocess.run(["git", "-C", str(KIT), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                           capture_output=True, check=True).stdout.decode().split("\0")
    hits = {}
    for f in files:
        p = KIT / f
        if not f or not p.is_file() or f == "kit_tools/private_terms.local":
            continue
        b = p.read_bytes()
        if b"\x00" in b[:4096]:
            continue
        common = shingles(b.decode("utf-8", "replace")) & corpus
        if common:
            hits[f] = len(common)
    print(f"owner_echo_check: corpus {len(corpus)} six-word shingles; {len(files)} files checked; "
          f"{len(hits)} files share a shingle")
    for f, n in sorted(hits.items(), key=lambda x: -x[1])[:200]:
        print(f"  {f}: {n}")
    print("RESULT:", "FAIL" if hits else "PASS")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
