"""Privacy check for every cell the ledger writes, using the kit's own scanner (kit_tools/scan_private.py).

Hard rules (names, hosts, e-mail, home paths, tokens, private links) run on every cell. The prose rules
run on free-text cells (not on formulas or bare links), with one exception described at
_prose_exempt_rows. The build fails when any cell has a finding.

Allowances: hard-rule matches accepted by kit_tools/scan_allowed_strings.tsv (reviewed exact strings, such
as the public repository URL), and provenance links into the public repository pinned to a commit or branch
below research/ or rounds/ (plus pull request links of contributed rounds). Every other finding fails.
"""
import importlib.util
import re

from . import paths

_SCANNER = None
_PUBLIC_REPO = re.escape(paths.GH.split("://", 1)[1])
PUBLIC_LINK = re.compile(
    "^" + _PUBLIC_REPO + r"/(?:(?:blob|tree)/[0-9A-Za-z._-]+/(?:research|rounds)(?:/[^\s]*)?|pull/\d+)$")


class PrivacyError(RuntimeError):
    """Raised when one or more cells fail the privacy check; the message lists sheet, cell and rule."""


def scanner():
    global _SCANNER
    if _SCANNER is None:
        path = paths.KIT / "kit_tools" / "scan_private.py"
        if not path.exists():
            raise PrivacyError(f"privacy scanner not found at {path}; the ledger cannot be checked, so it is not built")
        spec = importlib.util.spec_from_file_location("kit_scan_private", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _SCANNER = mod
    return _SCANNER


def findings(text, prose=True):
    """[(rule, match)] for one cell value (hard rules always, prose rules when `prose`)."""
    if not isinstance(text, str) or not text:
        return []
    sc = scanner()
    out = []
    is_formula = text.startswith("=")
    is_link = text.startswith("https://github.com/deucebucket/voynich")
    for line in text.splitlines() or [text]:
        for rule, m, key in sc.hard_findings(line):
            if rule == "private-link" and PUBLIC_LINK.match(m):
                continue
            # the same reviewed exact-string allowlist as the file scanner (e.g. the public repository URL)
            if rule != "private-link" and sc.string_allowed(rule, key, "ledger_tool/out/VOYNICH_EVIDENCE_LEDGER.xlsx", sc._allowed()):
                continue
            out.append((rule, m))
        if prose and not is_formula and not is_link:
            out.extend(sc.prose_findings(line, markdown=False))
    return out


RESEARCH_ONLY_SHEETS = ("Hypotheses", "Research Questions", "Provenance")


def _prose_exempt_rows(ws):
    """Rows whose text is excerpted from files below research/. Those files are scanned file by file with all
    rules (make scan), and the excerpts join several source lines into one cell, which gives false prose findings
    (inline-code EVA words, 'quoted' next to an apostrophe). Hard rules still apply to these rows. Rows that
    come from contributed rounds (rounds/c<NNN>/) and every tool-written cell get the full check."""
    if ws.title in RESEARCH_ONLY_SHEETS:
        return set(range(1, ws.max_row + 1))
    heads = {}
    hdr = None
    for r in range(1, min(ws.max_row, 12) + 1):
        for want in ("Row Origin", "Stated in", "Round"):
            for c in range(1, ws.max_column + 1):
                if ws.cell(r, c).value == want:
                    heads[want] = c
                    hdr = r
    rows = set()
    if hdr is None:
        return rows
    for r in range(hdr + 1, ws.max_row + 1):
        if "Row Origin" in heads:
            ok = str(ws.cell(r, heads["Row Origin"]).value or "").startswith("generated")
        elif "Stated in" in heads:
            ok = str(ws.cell(r, heads["Stated in"]).value or "").startswith("research/")
        else:
            ok = not re.match(r"c\d", str(ws.cell(r, heads["Round"]).value or ""))
        if ok:
            rows.add(r)
    return rows


def scan_workbook(wb):
    """[(sheet, cell, rule, match)] for every failing cell of an openpyxl workbook."""
    hits = []
    for ws in wb.worksheets:
        exempt = _prose_exempt_rows(ws) if ws.title != "Start Here" else set()
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    for rule, m in findings(c.value, prose=c.row not in exempt):
                        hits.append((ws.title, c.coordinate, rule, m))
    return hits


def check_workbook(wb):
    hits = scan_workbook(wb)
    if hits:
        lines = [f"privacy check failed for {len(hits)} finding(s); nothing was written:"]
        lines += [f"  {sheet}!{cell}: rule {rule}: {m[:80]}" for sheet, cell, rule, m in hits[:100]]
        if len(hits) > 100:
            lines.append(f"  ... {len(hits) - 100} more")
        raise PrivacyError("\n".join(lines))
    return 0


def check_text(label, text):
    """Check one block of text (for example the markdown rendering); raises PrivacyError with line numbers."""
    bad = []
    for i, line in enumerate(text.splitlines(), 1):
        for rule, m in findings(line, prose=False):
            bad.append(f"  {label}:{i}: rule {rule}: {m[:80]}")
    if bad:
        raise PrivacyError("privacy check failed:\n" + "\n".join(bad[:100]))
