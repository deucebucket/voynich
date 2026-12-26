"""Evidence-scoped wording for the public ledger.

scope(text) rewrites overclaiming words with the rules in research/docs/ledger/wording_rules.tsv
("proves" becomes "supports", "conclusively rejected" becomes "rejected under the tested controls", ...).
ALL-CAPS verdict tokens (CONFIRMED, CERTIFIED) are left alone; they are preregistered labels.

lint(text) lists what the tests forbid: a lint=yes rule phrase outside a negated disclaimer.
"""
import re
from pathlib import Path

from . import paths

RULES_PATH = paths.RESEARCH / "docs" / "ledger" / "wording_rules.tsv"
NEGATION = re.compile(r"\b(?:no|not|never|without|nor|neither|none|isn't|is not|aren't|n't|nothing)\b[^.;:]{0,40}$", re.I)
FALLBACK = "Project hypothesis (wording withheld from the public copy; see the source document)"
# Note lines that preserve earlier wording are the one place old phrasing may stay.
ORIGINAL_NOTE = "wording scoped"


def load_rules(path=RULES_PATH):
    rules = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        parts = ln.split("\t")
        pat = parts[0]
        repl = parts[1] if len(parts) > 1 else ""
        lint_ = (parts[2].strip().lower() == "yes") if len(parts) > 2 else True
        rules.append((re.compile(pat, re.I), repl, lint_, pat))
    return rules


_RULES = None


def rules():
    global _RULES
    if _RULES is None:
        _RULES = load_rules()
    return _RULES


def _negated(text, start):
    return bool(NEGATION.search(text[max(0, start - 60):start]))


def _case_like(src, out):
    if src[:1].isupper() and out[:1].islower():
        return out[:1].upper() + out[1:]
    return out


def scope(text):
    """Overclaim rewrite. Returns text unchanged when no rule with a replacement applies."""
    if not isinstance(text, str) or not text or text.startswith("="):
        return text
    orig = text
    for rx, repl, _lint, _p in rules():
        if repl == "" and not rx.pattern.endswith(r"\s+"):
            continue  # flag-only rule

        def sub(m, repl=repl, text=text):
            s = m.group(0)
            if s.isupper() and len(s) > 3:
                return s
            if _negated(text, m.start()):
                return s
            return _case_like(s, m.expand(repl))
        text = rx.sub(sub, text)
    if text == orig:
        return text
    return re.sub(r"(?<=\S)  +(?=\S)", " ", text)


def lint(text, allow_original_notes=True):
    """[(kind, phrase)] for every forbidden phrase left in a cell."""
    if not isinstance(text, str) or not text or text.startswith("="):
        return []
    lines = text.splitlines()
    if allow_original_notes:
        lines = [ln for ln in lines if ORIGINAL_NOTE not in ln]
    body = "\n".join(lines)
    out = []
    for rx, _repl, lint_, pat in rules():
        if not lint_:
            continue
        for m in rx.finditer(body):
            s = m.group(0)
            if s.isupper() and len(s) > 3:
                continue
            if _negated(body, m.start()):
                continue
            out.append(("overclaim", s.strip()))
    return out
