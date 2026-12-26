"""Round 101: year extraction from Briquet (1907) dictionary entries (shared by 1010b and 1010e).

A number 1270-1600 counts as a year only when it follows a place or a preposition, i.e. the text before it ends
with ',' or ';' after a word or after a year already accepted (not after a number or an archive shelfmark letter such as "B." or "n°"), or with
"de"/"en"/"vers"/"à". This keeps archive call numbers ("A. Côte-d'Or, B. 1094") out of the dates.
Abbreviated ranges are expanded: "1409-37" -> 1409, 1437."""
import re

YEAR = re.compile(r"(1[2-6]\d\d)(?:\s?[-–]\s?(\d{2,4}))?(?![\d])")
SHELF = re.compile(r"(?:^|[\s(])(?:[A-Z]{1,2}|n[°o]s?|N[°o]s?|vol|t|f[°o]l?|fos?|p|pp|reg|Reg|ms|mss|cote|cart|liasse|Lad)\.?\s*$")


def _ok_before(pre):
    pre = pre.rstrip()
    if re.search(r"(?:\bde|\ben|\bvers|\bà|\bin)$", pre):
        return True
    if not pre.endswith((",", ";")):
        return False
    tok = pre[:-1].rstrip()
    if not tok or tok[-1].isdigit():
        return False
    if SHELF.search(tok):
        return False
    return True


def years(txt):
    ys = []
    last_end = None
    for m in YEAR.finditer(txt):
        if m.start() > 0 and (txt[m.start() - 1].isdigit() or txt[m.start() - 1] in ".,"):
            continue
        follows_year = last_end is not None and re.fullmatch(r"\??\s*(?:,|;|et|ou)\s*", txt[last_end:m.start()])
        if not follows_year and not _ok_before(txt[:m.start()]):
            continue
        a = int(m.group(1))
        if not 1270 <= a <= 1600:
            continue
        ys.append(a)
        if m.group(2):
            b = m.group(2)
            b = int(b) if len(b) == 4 else int(str(a)[:4 - len(b)] + b)
            if a < b <= 1600 and b - a < 200:
                ys.append(b)
        last_end = m.end()
    return ys


def split_years(t):
    """main = before the first Var./Voy. marker; ident = after 'Var. ident.'; simil/diff; voy = literature refs."""
    parts = re.split(r"(Var\.?\s*ident\.?|Var\.?\s*simil\.?|Var\.?\s*diff\.?|—\s*Voy\.|-\s*Voy\.|Voy\.)", t)
    res = {"main": [], "ident": [], "simil": [], "voy": []}
    cur = "main"
    for p in parts:
        pl = p.replace(" ", "").lower()
        if pl.startswith("var.ident") or pl.startswith("varident"):
            cur = "ident"; continue
        if pl.startswith(("var.simil", "varsimil", "var.diff", "vardiff")):
            cur = "simil"; continue
        if "voy." in pl:
            cur = "voy"; continue
        res[cur] += years(p)
    return res
