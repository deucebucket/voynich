"""Which of the standard controls a round's results files actually contain, plus the report's own
positive-control sentence (quoted, not paraphrased)."""
import json
import os
import re

from . import mdtext as md

FAMILIES = [
    ("bede", "Bede (Latin)", re.compile(r"bede", re.I), {"latin"}),
    ("dante", "Dante (Italian)", re.compile(r"dante", re.I), {"italian"}),
    ("enc", "Encrypted Latin", re.compile(r"enc(rypted)?_?lat|lat(in)?_?enc|substitut|cipher_?lat", re.I),
     {"encrypted_latin"}),
    ("timm", "Timm-style generated", re.compile(r"timm|schinner", re.I), {"generated", "timm"}),
    ("shuf", "Shuffled Voynich", re.compile(r"shuf", re.I), {"shuffled"}),
]
POS_KEY = re.compile(r"(^|_)(pos(itive)?|pc|planted|plant)(_|$)|^PC[-_]|positive_control", re.I)
TEXT_RX = {
    "bede": re.compile(r"\bBede\b"),
    "dante": re.compile(r"\bDante\b"),
    "enc": re.compile(r"encrypt|substitution[- ]ciph|enciphered Latin", re.I),
    "timm": re.compile(r"\bTimm\b"),
    "shuf": re.compile(r"shuffl", re.I),
}
MAX_FILE = 25_000_000


def _keys(obj, out, limit=200_000):
    stack = [obj]
    n = 0
    while stack and n < limit:
        o = stack.pop()
        n += 1
        if isinstance(o, dict):
            for k, v in o.items():
                out.add(str(k))
                if isinstance(v, (dict, list)):
                    stack.append(v)
                elif isinstance(v, str) and len(v) < 60:
                    out.add(v)
        elif isinstance(o, list):
            stack.extend(x for x in o[:2000] if isinstance(x, (dict, list, str)))
            out.update(x for x in o[:2000] if isinstance(x, str) and len(x) < 60)


def round_keys(root, results_dirs, files):
    """{file: set(keys and short string values)} for every results JSON in the round."""
    out = {}
    for d in results_dirs:
        for f in files:
            if f.startswith(d + "/") and f.endswith(".json"):
                try:
                    if os.path.getsize(root / f) > MAX_FILE:
                        continue
                    ks = set()
                    _keys(json.loads((root / f).read_text(encoding="utf-8")), ks)
                    out[f] = ks
                except Exception:
                    continue
    return out


def positive_control_sentence(text):
    """First sentence mentioning a positive control, never crossing a heading or a table row."""
    for block in md.paragraphs(text):
        lines = [ln for ln in block.splitlines() if not ln.lstrip().startswith(("#", "|", "---", "```"))]
        t = md.plain("\n".join(lines))
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z(*`])", t):
            if re.search(r"positive control|\bPC[-_ ][A-Z]", sent, re.I) and len(sent) > 15:
                return md.trim(sent.strip(), 400)
    return ""


def outcome(sentence):
    s = sentence
    if not s:
        return ""
    fail = re.search(r"\bFAIL(ED|S)?\b|\bfail(ed|s)?\b|\bnot detected\b|\bmissed\b", s)
    ok = re.search(r"\bPASS(ED|ES)?\b|\bpass(ed|es)?\b|\bdetect(ed|s)\b|\brecovered\b", s)
    if ok and not fail:
        return "PASS"
    if fail and not ok:
        return "FAIL"
    if ok and fail:
        return "MIXED (see sentence)"
    return "see sentence"


def summarize(keys_by_file, report_text):
    """Per family: (cell text, method). Results files first, report text second."""
    res = {}
    for fid, _label, rx, exact in FAMILIES:
        hits = {}
        for f, ks in keys_by_file.items():
            m = sorted(k for k in ks if rx.search(k) or k.lower() in exact)
            if m:
                hits[f] = m
        if hits:
            f0 = sorted(hits)[0]
            more = f" (+{len(hits) - 1} more files)" if len(hits) > 1 else ""
            res[fid] = (f"yes: {', '.join(hits[f0][:3])} in {f0}{more}", "results JSON keys")
        elif report_text and TEXT_RX[fid].search(report_text):
            res[fid] = ("mentioned in report; no matching key in results JSON", "report text")
        else:
            res[fid] = ("not found", "searched results JSON keys and report text")
    pos = {}
    for f, ks in keys_by_file.items():
        m = sorted(k for k in ks if POS_KEY.search(k))
        if m:
            pos[f] = m
    res["pos_keys"] = (f"{', '.join(pos[sorted(pos)[0]][:3])} in {sorted(pos)[0]}" if pos else "", "results JSON keys")
    return res
