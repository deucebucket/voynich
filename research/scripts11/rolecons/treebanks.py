"""Treebank registry.  For every treebank: where the files are, its textbook word-order
class, and a rule that turns a sentence into (stream, order, real_doc, newpar):

  stream    sentences are only ever joined inside one stream
  order     integer; sentences in a stream are sorted by it and a gap > MAX_GAP starts a
            new contiguous run (a run is the proxy for "same source, consecutive")
  real_doc  True if the stream IS a real document (chapter, charter, canto, article)
  newpar    True if a real '# newpar' starts at this sentence (only used when the
            treebank's paragraphs are real and larger than a sentence)
"""
import re

MAX_GAP = 3
_num_tail = re.compile(r"^(.*?)[-_:]?s?(\d+)$")


def _tail(sid):
    m = _num_tail.match(sid)
    return (m.group(1), int(m.group(2))) if m else (sid, 0)


def r_proiel(s, fi, n, state):
    return s["comments"]["source"], int(s["comments"]["sent_id"]), True, False


def r_ittb(s, fi, n, state):
    work, num = s["comments"]["reference"].rsplit("-s", 1)
    return work, int(num), False, False


def r_llct(s, fi, n, state):
    m = re.match(r"document_id='([^']*)'-span='(\d+)'", s["comments"]["reference"])
    return m.group(1), int(m.group(2)), True, False


def r_sid_tail(s, fi, n, state):
    stream, num = _tail(s["comments"]["sent_id"])
    return stream, num, False, False


def r_it_old(s, fi, n, state):
    stream, num = _tail(s["comments"]["sent_id"])
    m = re.search(r"Canto=(\d+)", s["misc0"])
    canto = m.group(1) if m else state.get("canto", "0")
    state["canto"] = canto
    return f"{stream}:{canto}", num, True, False


def r_file_order(s, fi, n, state):
    return f"file{fi}", n, False, False


def r_kaist(s, fi, n, state):
    doc, num = s["comments"]["sent_id"].rsplit("-s", 1)
    return doc, int(num), True, False


def r_newdoc(s, fi, n, state):
    c = s["comments"]
    for k in ("newdoc id", "newdoc"):
        if k in c:
            state["doc"] = f"{fi}:{c[k] or n}"
    return state.get("doc", f"file{fi}"), n, True, ("newpar" in c or "newpar id" in c)


TB = {
    # name: (dir, file prefix, textbook order class, rule, uses real newpar, role)
    "la_proiel": ("UD_Latin-PROIEL", "la_proiel", "free(SOV-leaning)", r_proiel, False, "eval"),
    "la_ittb": ("UD_Latin-ITTB", "la_ittb", "free(SOV-leaning)", r_ittb, False, "eval"),
    "la_llct": ("UD_Latin-LLCT", "la_llct", "free(SOV-leaning)", r_llct, False, "eval"),
    "it_isdt": ("UD_Italian-ISDT", "it_isdt", "SVO", r_sid_tail, False, "eval"),
    "it_old": ("UD_Italian-Old", "it_old", "SVO", r_it_old, False, "eval"),
    "it_vit": ("UD_Italian-VIT", "it_vit", "SVO", r_sid_tail, False, "source"),
    "en_ewt": ("UD_English-EWT", "en_ewt", "SVO", r_newdoc, True, "eval"),
    "es_ancora": ("UD_Spanish-AnCora", "es_ancora", "SVO", r_newdoc, False, "eval"),
    "hi_hdtb": ("UD_Hindi-HDTB", "hi_hdtb", "SOV", r_file_order, False, "eval"),
    "ko_kaist": ("UD_Korean-Kaist", "ko_kaist", "SOV", r_kaist, False, "eval"),
    "tr_boun": ("UD_Turkish-BOUN", "tr_boun", "SOV", r_sid_tail, False, "eval"),
    "ja_gsd": ("UD_Japanese-GSD", "ja_gsd", "SOV", r_file_order, False, "source"),
    "ga_idt": ("UD_Irish-IDT", "ga_idt", "VSO", r_sid_tail, False, "eval"),
    "ar_padt": ("UD_Arabic-PADT", "ar_padt", "VSO", r_newdoc, False, "eval"),
    "cy_ccg": ("UD_Welsh-CCG", "cy_ccg", "VSO", r_newdoc, False, "source"),
}
