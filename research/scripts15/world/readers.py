"""Readers: raw file(s) -> list of raw word strings (surface forms, punctuation still
attached where the source has it; the romanizer drops what is not a letter)."""
import json
import re
import zipfile

from .paths import RAW


def conllu(paths, sent_ok=None, join=True):
    """Written words of CoNLL-U files.
      * a multiword-token range (id 'a-b') gives ONE word, its syntactic parts are skipped,
        so clitic chains in Arabic, Hebrew, Coptic etc. stay written words;
      * with join=True, a token marked SpaceAfter=No is joined to the next token unless
        that is punctuation (treebanks such as Classical Armenian split proclitics without
        a range line).  join=False is for scripts without word spaces (Chinese, Tibetan),
        where the treebank's own word segmentation is the only one there is;
      * PUNCT tokens and empty nodes are skipped.
    sent_ok(sent_id, source) -> bool filters sentences."""
    out = []
    for p in paths:
        sid = src = ""
        keep, skip_to, glue = True, 0, False
        with open(p, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#"):
                    if line.startswith("# sent_id"):
                        sid = line.split("=", 1)[1].strip()
                        keep = sent_ok(sid, src) if sent_ok else True
                    elif line.startswith("# source"):
                        src = line.split("=", 1)[1].strip()
                    continue
                if not line.strip():
                    skip_to, glue = 0, False
                    continue
                if not keep:
                    continue
                c = line.rstrip("\n").split("\t")
                if len(c) < 10 or "." in c[0]:
                    continue
                if "-" in c[0]:
                    skip_to = int(c[0].split("-")[1])
                elif int(c[0]) <= skip_to:
                    continue
                elif c[3] == "PUNCT":
                    glue = False
                    continue
                if glue and out:
                    out[-1] += c[1]
                else:
                    out.append(c[1])
                glue = join and "SpaceAfter=No" in c[9]
    return out


def proiel_conll(paths):
    """PROIEL/ISWOC CoNLL-X export: column 2 is the word form; no punctuation tokens."""
    out = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            for line in f:
                c = line.split("\t")
                if len(c) > 3 and c[0].isdigit():
                    out.append(c[1])
    return out


_SEG = re.compile(r"<seg id=['\"]b\.(\w+)\.(\d+)\.(\d+)['\"][^>]*>(.*?)</seg>", re.S)
NT_BOOKS = ("MAT", "MAR", "LUK", "JOH", "ACT")


def bible(path, min_words=45000):
    """bible-corpus XML.  Preference: the New Testament from Matthew 2 on (Matthew 1 is a
    name list), so that every bible-derived corpus is the same passage in translation.
    Falls back to the whole file when the NT part is shorter than min_words."""
    segs = [(m.group(1), int(m.group(2)), m.group(4)) for m in _SEG.finditer(open(path, encoding="utf-8").read())]
    nt = [t for b, ch, t in segs if b in NT_BOOKS and not (b == "MAT" and ch == 1)]
    words = " ".join(nt).split()
    part = "NT from Matthew 2"
    if len(words) < min_words:
        words, part = " ".join(t for _, _, t in segs).split(), "whole file"
    return words, part


def quran(path):
    out = []
    for line in open(path, encoding="utf-8"):
        c = line.rstrip("\n").split("|")
        if len(c) == 3 and c[0].isdigit():
            out += c[2].split()
    return out


def shahnameh(path, skip=2000):
    """Hemistich lines start with '|'.  The first `skip` hemistichs (prologue, praise
    sections) are kept; nothing is dropped except non-verse lines."""
    out = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("|"):
            out += line[1:].split()
    return out


def geez_json(paths):
    out = []
    for p in paths:
        d = json.load(open(p, encoding="utf-8"))
        for ch in sorted(d["chapters"], key=lambda c: c["chapter"]):
            for v in sorted(ch["verses"], key=lambda v: v["verse"]):
                out += (v["text"].get("gez") or "").replace("፡", " ").split()
    return out


def wiki_extracts(paths):
    out = []
    for p in paths:
        d = json.load(open(p, encoding="utf-8"))
        for page in d.get("query", {}).get("pages", {}).values():
            out += page.get("extract", "").split()
    return out


def unihan_mandarin():
    """{character: first kMandarin reading} from the Unihan database."""
    tab = {}
    with zipfile.ZipFile(RAW / "unihan" / "Unihan.zip") as z:
        for line in z.read("Unihan_Readings.txt").decode("utf-8").splitlines():
            if "\tkMandarin\t" in line:
                cp, _, val = line.split("\t")
                tab[chr(int(cp[2:], 16))] = val.split()[0]
    return tab
