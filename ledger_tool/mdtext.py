"""Markdown slicing helpers. They cut text out of reports; they never rewrite it."""
import re

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def headings(lines):
    out = []
    in_code = False
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING.match(ln)
        if m:
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def title(text):
    for _i, lvl, txt in headings(text.splitlines()):
        if lvl == 1:
            return plain(txt)
    for _i, _lvl, txt in headings(text.splitlines()):
        return plain(txt)
    return None


def section(text, pattern, nth=0):
    """(heading, body) of the nth heading matching `pattern` (any level >= 2), up to the next
    heading of the same or a higher level; None if absent."""
    lines = text.splitlines()
    hs = headings(lines)
    rx = re.compile(pattern, re.I)
    seen = 0
    for k, (i, lvl, txt) in enumerate(hs):
        if not rx.search(txt):
            continue
        if seen < nth:
            seen += 1
            continue
        end = len(lines)
        for (j, l2, _t) in hs[k + 1:]:
            if l2 <= lvl:
                end = j
                break
        return txt, "\n".join(lines[i + 1:end]).strip()
    return None


def intro(text):
    """Text after the first H1 and before the first lower heading."""
    lines = text.splitlines()
    hs = headings(lines)
    start = 0
    for i, lvl, _t in hs:
        if lvl == 1:
            start = i + 1
            break
    end = len(lines)
    for i, lvl, _t in hs:
        if i >= start and lvl >= 2:
            end = i
            break
    return "\n".join(lines[start:end]).strip()


def paragraphs(text):
    return [b.strip() for b in re.split(r"\n\s*\n", text or "") if b.strip()]


SUMMARY_HEADINGS = (r"^(verdicts?|short answers?|result in short|results? in one|summary|abstract|bottom line|"
                    r"headline|key results|outcome|conclusions?|what (this|the round) (found|shows))\b")


def summary(text):
    """A short summary, cut from the text without rewriting: the report's verdict/summary section if it has one, else the
    first prose paragraph after the title. Returns (method, text)."""
    sec = section(text, SUMMARY_HEADINGS)
    if sec and sec[1].strip():
        body = _first_prose(sec[1])
        if body:
            return f"section '{plain(sec[0])}'", body
    for prefix in ("**Verdict", "**Short answer", "**Result", "**Summary"):
        for block in paragraphs(text):
            if block.startswith(prefix):
                return f"paragraph starting '{prefix.strip('*')}'", block
    body = _first_prose(intro(text))
    if body:
        return "first paragraph", body
    body = _first_prose(text)
    return ("first paragraph", body) if body else ("none", "")


def _first_prose(body):
    for block in paragraphs(body):
        if block.startswith(("|", "```", "#", "<!--")):
            continue
        return block
    return ""


def code_block_after(text, pattern):
    """First fenced code block inside the section whose heading matches `pattern`."""
    sec = section(text, pattern)
    if not sec:
        return None
    m = re.search(r"```[a-z]*\n(.*?)```", sec[1], re.S)
    return m.group(1).strip() if m else None


def split_row(line):
    """Cells of a pipe-table row; honours escaped pipes."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells = re.split(r"(?<!\\)\|", s)
    return [c.strip().replace("\\|", "|") for c in cells]


def table_rows(text, first_col_regex=r".+"):
    rx = re.compile(first_col_regex)
    rows = []
    for ln in (text or "").splitlines():
        if ln.startswith("|") and ln.rstrip().endswith("|"):
            cells = split_row(ln)
            if cells and rx.match(cells[0]) and not re.fullmatch(r":?-{2,}:?", cells[0]):
                rows.append(cells)
    return rows


def plain(text):
    """Strip markdown emphasis, code ticks and link syntax; collapse whitespace. Words unchanged."""
    if text is None:
        return ""
    t = str(text)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = t.replace("**", "").replace("__", "")
    t = re.sub(r"(?<![\w`])\*(?!\s)([^*\n]+?)\*(?!\w)", r"\1", t)
    t = t.replace("`", "")
    t = re.sub(r"[ \t]*\n[ \t]*", " ", t)
    t = re.sub(r"\s{2,}", " ", t)
    return t.strip()


def trim(text, limit, note=" [...]"):
    text = text or ""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    k = max(cut.rfind(". "), cut.rfind("; "))
    if k > limit * 0.6:
        cut = cut[:k + 1]
    return cut.rstrip() + note
