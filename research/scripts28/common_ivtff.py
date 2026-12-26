"""Minimal IVTFF reader for the ZL (EVA) and GC (v101) files in ledger/sources/voynich_nu_transliterations/."""
import re

SRC = "ledger/sources/voynich_nu_transliterations"


def read_ivtff(path, first_alt=True):
    """{locus 'f66r.30': (locus type '+L0', text)} with comments, ligature braces and alternatives resolved;
    @NNN; codes become '?'; '<->' and '<~>' (drawing breaks) become word breaks."""
    out = {}
    for line in open(path, encoding="latin-1"):
        if not line.startswith("<f") or ">" not in line:
            continue
        m = re.match(r"<(f[0-9]+[rv][0-9]*)\.([0-9a-z]+),([^>]*)>\s*(.*)", line.rstrip("\r\n"))
        if not m:
            continue
        loc = f"{m.group(1)}.{m.group(2)}"
        t = m.group(4)
        t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{[^}]*\}", "", t) if not first_alt else t.replace("{", "").replace("}", "")
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1" if first_alt else "?", t)
        t = re.sub(r"@[0-9]+;", "?", t)
        out[loc] = (m.group(3), t)
    return out


def words(t, uncertain_space=True):
    return [w for w in re.split(r"[.,]" if uncertain_space else r"[.]", t) if w]
