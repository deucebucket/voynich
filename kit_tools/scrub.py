#!/usr/bin/env python3
"""Mechanical scrub of text files under research/ before human/agent review.

Applies only safe, mechanical replacements; quotations still need a reading (see docs/MAINTAINERS.md).
Private terms (names, host names) and private layout names are loaded at run time from KIT_PRIVATE_TERMS or a
local terms file outside the repository (see scan_private.py); nothing about them is stored in this file.

    python3 kit_tools/scrub.py research/scripts17/REPORT17_GALLOWS_STROKES.md [...]
    python3 kit_tools/scrub.py --pending            # every PENDING-REVIEW text file in research_export.tsv

Replacements
  links into the private working repository   pinned blob/tree links -> research/<path>; issues/pulls ->
                                              "source issue #N" / "source PR #N"; wiki -> "project wiki (not public)"
  the account handle outside the public URL   -> "the project owner" (prose) / "research-kit" (code)
  local paths                                 the working-repo root -> repo-relative; other home paths -> $HOME/...;
                                              agent scratch paths -> <tmp>
  private layout names                        run-time "layout:" entries of the private terms file -> their
                                              replacement (worktree, directory, repository, branch, session names)
  private terms                               their replacement from the local terms file (prose: a capitalised
                                              name whose replacement is "owner" becomes "the project owner")
  tailnet host                                -> "localhost"
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "kit_tools"))
import scan_private as SP  # noqa: E402

PROSE = {".md", ".txt", ".rst", ".yaml", ".yml", ".html", ".tsv", ".csv"}

_LINK_END = r"[^\s)\"'>\]]"
_REPO = r"https?://github\.com/deucebucket/voynich"
LINK_SUBS = [
    (re.compile(_REPO + r"/(?:blob|tree)/[0-9a-f]{7,40}/(" + _LINK_END + r"+)"), r"research/\1"),
    (re.compile(_REPO + r"/(?:blob|tree)/main/(" + _LINK_END + r"+)"), r"research/\1"),
    (re.compile(_REPO + r"/issues/(\d+)(?:#[\w-]+)?"), r"source issue #\1"),
    (re.compile(_REPO + r"/pull/(\d+)(?:#[\w-]+)?"), r"source PR #\1"),
    (re.compile(_REPO + r"/(?:wiki|commit|compare|releases)" + _LINK_END + "*"), "project wiki or history (not public)"),
    (re.compile(_REPO + r"-[a-z]+" + _LINK_END + "*"), "the project's working repository"),
    (re.compile(r"https?://github\.com/deucebucket/(?!voynich(?:[/\s)\"'>\]]|$))" + _LINK_END + "*"), "[link to another repository removed]"),
    (re.compile(r"(?i)\bdeucebucket/voynich(?:-[a-z]+)?\b(?!/)"), "the project's working repository"),
    (re.compile(r"(?i)\bdeucebucket/(?!voynich\b)[\w.-]+"), "an external repository"),
    (re.compile(r"(?i)\bgdrive:[^\s\"'`;)]*"), "[private backup location]"),
    (re.compile(r"(?i)https?://(?:drive|docs)\.google\.com/(?!spreadsheets/d/1ACHZz8mBUOxB9PRWtcV8unBqEdjCCLMNyAqzX3vn7TE)[^\s\"'`)>\]]*"), "[private Drive link removed]"),
]
PATH_SUBS = [
    # the working checkout root (any .../projects/<repo>/ under a home dir) -> repo-relative
    (re.compile(r"(?:/var)?/home/[A-Za-z0-9._-]+/(?:[\w.-]+/){0,6}?projects/[\w.-]+/"), ""),
    (re.compile(r"(?:/var)?/home/[A-Za-z0-9._-]+/(?:[\w.-]+/){0,6}?projects/[\w.-]+\b"), "."),
    (re.compile(r"(?<![\w/])~/(?:[\w.-]+/){0,6}?projects/[\w.-]+/"), ""),
    (re.compile(r"(?<![\w/])~/(?:[\w.-]+/){0,6}?projects/[\w.-]+\b"), "."),
    (re.compile(r"(?:/var)?/home/[A-Za-z0-9._-]+/"), "$HOME/"),
    (re.compile(r"(?<![\w/~.$])~/"), "$HOME/"),
    (re.compile(r"/run/user/\d+"), "<runtime-dir>"),
]
TS_HOST = re.compile(r"\b[\w-]+\.[\w-]+\.ts\.net\b")


def _layout_sub(text: str) -> str:
    """Replace private layout names (run-time "layout:" entries of the private terms file) by their replacement."""
    if SP.LAYOUT_RX is None:
        return text
    repl_of = {t: (r if r is not None else "[private]") for t, _w, r in SP.PRIVATE_LAYOUT}
    return SP.LAYOUT_RX.sub(lambda m: repl_of.get(m.group(0).lower(), "[private]"), text)


def _name_sub(text: str, prose: bool) -> str:
    """Replace private terms (loaded at run time, see scan_private.load_private_terms) by their replacement:
    in prose a capitalised term becomes "the project owner" when its replacement is "owner"."""
    if SP.PRIVATE_RX is None:
        return text
    repl_of = {t: (r or "redacted") for t, _w, r in SP.PRIVATE_TERMS}

    def sub(m):
        w = m.group(0)
        rep = repl_of.get(w.lower(), "redacted")
        if prose and rep == "owner" and w[:1].isupper() and not w.isupper():
            return "the project owner"
        if w.isupper():
            return rep.upper()
        return rep.capitalize() if w[:1].isupper() else rep
    text = SP.PRIVATE_RX.sub(sub, text)
    if prose:
        text = re.sub(r"(^|[.!?]\s+|\n\s*[-*>]\s*|\|\s*|#\s*|\*\*)the project owner", lambda m: m.group(1) + "The project owner", text)
    return text


_STOPCH = set(" \t\n\r'\"`()<>,;")


def _sub_scratch(text: str) -> str:
    """Replace whole agent scratch paths (anything around 'tmpdir/claude-<n>' up to a delimiter) by <tmp>."""
    out, pos = [], 0
    while True:
        i = text.find("tmpdir/claude-", pos)
        if i < 0:
            out.append(text[pos:])
            return "".join(out)
        a = i
        while a > pos and text[a - 1] not in _STOPCH:
            a -= 1
        b = i
        while b < len(text) and text[b] not in _STOPCH:
            b += 1
        out.append(text[pos:a] + "<tmp>")
        pos = b


_PATH_HINTS = ("/home/", "~/", "tmpdir/", "/run/user")


def scrub_text(text: str, ext: str) -> str:
    prose = ext in PROSE
    # Paths first: a home path contains the account handle, and the handle rules of LINK_SUBS would otherwise
    # rewrite the middle of the path and leave its "/home/" prefix behind.
    if "tmpdir/claude-" in text:
        text = _sub_scratch(text)
    if any(h in text for h in _PATH_HINTS):
        for rx, rep in PATH_SUBS:
            text = rx.sub(rep, text)
    if any(h in text.lower() for h in ("github.com", "deucebucket", "gdrive:", "google.com")):
        for rx, rep in LINK_SUBS:
            text = rx.sub(rep, text)
    text = _layout_sub(text)
    text = TS_HOST.sub("localhost", text)
    text = re.sub(r"(?i)\btail(?:net|scale)\b", "local network", text)
    text = re.sub(r"(?i)deucebucket", "the project owner" if prose else "research-kit", text)
    text = _name_sub(text, prose)
    return text


def main(argv):
    paths = []
    if "--pending" in argv:
        rows = (KIT / "kit_tools" / "research_export.tsv").read_text().splitlines()[1:]
        for ln in rows:
            p = ln.split("\t")
            if len(p) > 5 and p[5] == "PENDING-REVIEW":
                paths.append(KIT / p[0])
    paths += [Path(a) for a in argv if not a.startswith("--")]
    n = 0
    for p in paths:
        p = p if p.is_absolute() else (KIT / p)
        try:
            t = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        new = scrub_text(t, p.suffix.lower())
        if new != t:
            p.write_text(new, encoding="utf-8")
            n += 1
    print(f"scrub: {n} of {len(paths)} files changed")


if __name__ == "__main__":
    main(sys.argv[1:])
