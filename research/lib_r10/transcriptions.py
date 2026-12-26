"""Every Voynich transliteration in ledger/sources/voynich_nu_transliterations/, in the lib10 token format.

    from lib_r10 import transcriptions as T
    toks = T.load("rf", view="running", carving="glyph", spaces="split")
    T.coverage_report()            # alignment of every transcription against lib10 corpus 10b

TRANSCRIPTIONS (id -> IVTFF file, alphabet).  The files are the IVTFF editions published on
voynich.nu (Zandbergen); ledger/sources/ is not in git.  Fetch: download each file from
https://www.voynich.nu/transcr.html (the "IVTFF" links; ZL3b-n.txt, IT2a-n.txt, RF1b-e.txt,
GC2a-n.txt, CD2a-n.txt, FG2a-n.txt) into ledger/sources/voynich_nu_transliterations/, or restore
the folder from the project Drive backup (AGENTS.md, "Data not in git").  In a worktree, symlink ledger/sources to the main
checkout's copy, or set LIB_R10_SOURCES.

    zl     ZL3b-n.txt   EVA    Zandbergen-Landini 3b (the source of lib10's corpus, via HF)
    it     IT2a-n.txt   EVA    Takahashi (EvaT)
    rf     RF1b-e.txt   EVA    Reddy-Knight / RF 1b ("Eva-"; no paragraph markers, see pi below)
    gc     GC2a-n.txt   v101   Glen Claston's v101 (own glyph alphabet, ~160 symbols)
    cd     CD2a-n.txt   Currier  Currier/D'Imperio (partial: about 40% of the lines)
    fg     FG2a-n.txt   FSG    First Study Group (Reeds 1994 file)
    lib10  (no file)    EVA    lib10 corpus 10b (data10/corpora10b.json, HF Ched-ai/voynich-eva of ZL),
                               the reference every other transcription is aligned to

FSG.txt and voyn_101.txt in the same folder are the pre-IVTFF originals of fg and gc; they are not
loaded separately (same content, older format).

TOKEN FORMAT: identical keys to lib10 (see scripts10/lib10.py docstring):
    w u pg ln li lf pi brk cu hd se   + Voynich extras sa lt loc par ok   + tr (transcription id),
    wid (f"{ln}.{k}", the k-th word of the line in the raw view), gl (glyph string before carving:
    the word as written in the file, uncertain-space merges included).
  pg   folio id as in the file (f1r, f67r1, fRos)       ln  f"{pg}:{line}" (lib10 uses the same form)
  li/lf  recomputed over the kept tokens of each line (as lib10's views do)
  brk  True when a dropped record sat between this token and the previous one on the same page
  cu/hd/se  from the IVTFF page header ($L, $H, $I).  $I is mapped to lib10's section names
       (T text_only, H herbal, A astronomical, Z zodiac, B biological, C cosmological,
       P pharmaceutical, S stars).  On ZL this reproduces lib10's page metadata exactly (coverage_report).
  pi   paragraph-initial: the first word of a line that starts with the IVTFF paragraph marker <%>.
       RF has no <%> markers: its paragraph starts are taken from ZL by locus (pi_source "zl_locus"),
       and a line whose locus ZL lacks falls back to the locus position character '@'.
  lt   paragraph / label / circle / radius from the locus type letter (P L C R); other -> "other"
  sa   "certain" (.), "uncertain" (,), None at line end
  ok   EVA files: word matches (?:[a-z]|@NNN;|')+ (the corpus-10b rule).  Character alphabets
       (gc, cd, fg): word is non-empty and has no '?' (illegible).  Words with ok=False are only in
       view="raw" (u=None).

TEXT CLEANING (same for every file): inline comments <!...> removed; <-> and <~> (drawing
interruptions) are word breaks; any other <...> removed; [a:b] alternatives -> first reading;
ligature braces {..} removed with their content kept; @NNN; rare-glyph codes kept as one unit "@NNN"
(as corpus 10b).  EVA words are lower-cased (two files contain a single capital I).

VIEWS: "raw" every word record; "all" ok words, every line type; "running" ok words of paragraph
lines only (labels, circles, radii removed; brk set where they were).

ILLEGIBLE: "drop" (default; a word with '?' is ok=False) or "strip" (delete the '?' characters first;
this is what the HF source of lib10 did, and with it ZL matches lib10 on 99.9% of lines).

SPACES: "split" (default; ',' uncertain spaces are word breaks, as lib10) or "merge" (a word followed
by an uncertain space is joined to the next word on the same line, lib10.merge_uncertain_spaces
semantics; the merged word keeps the first word's metadata).
"""
import collections
import functools
import re

from . import paths
from . import carvings as C

TRANSCRIPTIONS = {
    "zl": ("ZL3b-n.txt", "eva"),
    "it": ("IT2a-n.txt", "eva"),
    "rf": ("RF1b-e.txt", "eva"),
    "gc": ("GC2a-n.txt", "v101"),
    "cd": ("CD2a-n.txt", "currier"),
    "fg": ("FG2a-n.txt", "fsg"),
    "lib10": (None, "eva"),
}
FILE_TRANSCRIPTIONS = [k for k, (f, _) in TRANSCRIPTIONS.items() if f]
EVA_ALPHABETS = {"eva"}
SECTION_CODES = {"T": "text_only", "H": "herbal", "A": "astronomical", "Z": "zodiac", "B": "biological",
                 "C": "cosmological", "P": "pharmaceutical", "S": "stars"}
LINE_TYPES = {"P": "paragraph", "L": "label", "C": "circle", "R": "radius"}
VIEWS = ("raw", "all", "running")
SPACES = ("split", "merge")
ILLEGIBLE = ("drop", "strip")

_PAGE_RE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*<!(.*)>")
_LOC_RE = re.compile(r"^<(f[0-9A-Za-z]+)\.([0-9A-Za-z]+),([^>]*)>\s*(.*)$")
_OK_EVA = re.compile(r"(?:[a-z]|@\d+;|')+")


def alphabet_of(tid):
    return TRANSCRIPTIONS[tid][1]


def available():
    """Transcription ids whose source file is present (lib10 needs data10/corpora10b.json)."""
    out = []
    for tid, (fname, _) in TRANSCRIPTIONS.items():
        if fname is None:
            if (paths.DATA10 / "corpora10b.json").exists():
                out.append(tid)
        elif (paths.SOURCES / fname).exists():
            out.append(tid)
    return out


def _clean_text(raw):
    """IVTFF line body -> (text with only . and , separators, paragraph_start_marker)."""
    t = re.sub(r"<![^>]*>", "", raw)
    para = "<%>" in t
    t = re.sub(r"<[-~]>", ".", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*)(?::[^\]]*)+\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"\s+", "", t)
    return t, para


def _split_words(text):
    """[(word, space_after)] with space_after 'certain' / 'uncertain' / None (line end)."""
    out, cur = [], ""
    for ch in text:
        if ch in ".,":
            if cur:   # an empty word between two separators is dropped (the first separator counts)
                out.append([cur, "certain" if ch == "." else "uncertain"])
            cur = ""
        else:
            cur += ch
    if cur:
        out.append([cur, None])
    elif out:
        out[-1][1] = None
    return [tuple(x) for x in out]


@functools.lru_cache(maxsize=None)
def parse_file(tid):
    """Parsed IVTFF file: {"pages": {pg: header dict}, "lines": [{pg, loc_id, ln, loc, lt, para, words}]}."""
    fname, _ = TRANSCRIPTIONS[tid]
    if fname is None:
        raise ValueError("lib10 has no IVTFF file")
    path = paths.SOURCES / fname
    if not path.exists():
        raise FileNotFoundError(f"{path} missing: see the lib_r10.transcriptions docstring for how to fetch it")
    pages, lines = {}, []
    with open(path, encoding="latin-1") as f:
        for line in f:
            line = line.rstrip("\r\n")
            m = _PAGE_RE.match(line)
            if m:
                pages.setdefault(m.group(1), dict(re.findall(r"\$(\w)=(\w+)", m.group(2))))
                continue
            m = _LOC_RE.match(line)
            if not m:
                continue
            pg, lid, loc, body = m.groups()
            text, para = _clean_text(body)
            lt = LINE_TYPES.get(loc[1:2], "other") if len(loc) >= 2 else "other"
            lines.append({"pg": pg, "loc_id": f"{pg}.{lid}", "ln": f"{pg}:{lid}", "loc": loc, "lt": lt,
                          "para": para, "words": _split_words(text)})
    return {"pages": pages, "lines": lines}


@functools.lru_cache(maxsize=None)
def _zl_para_loci():
    return frozenset(l["loc_id"] for l in parse_file("zl")["lines"] if l["para"])


def _ok(word, alphabet):
    if alphabet in EVA_ALPHABETS:
        return _OK_EVA.fullmatch(word) is not None
    return bool(word) and "?" not in word


def _raw_records(tid, illegible="drop"):
    """Every word record of a file, file order, before view filtering and carving."""
    P = parse_file(tid)
    alphabet = alphabet_of(tid)
    has_markers = any(l["para"] for l in P["lines"])
    zl_para = None if has_markers else (_zl_para_loci() if (paths.SOURCES / TRANSCRIPTIONS["zl"][0]).exists()
                                         else frozenset())
    zl_loci = None
    if not has_markers:
        zl_loci = frozenset(l["loc_id"] for l in parse_file("zl")["lines"]) if zl_para else frozenset()
    recs, par_k, cur_par = [], collections.Counter(), {}
    for l in P["lines"]:
        hdr = P["pages"].get(l["pg"], {})
        if has_markers:
            para_start = l["para"]
        elif l["loc_id"] in zl_loci:
            para_start = l["loc_id"] in zl_para
        else:
            para_start = l["loc"][:1] == "@" and l["lt"] == "paragraph"
        para_start = para_start and l["lt"] == "paragraph"
        if l["lt"] == "paragraph" and (para_start or l["pg"] not in cur_par):
            par_k[l["pg"]] += 1
            cur_par[l["pg"]] = f"{l['pg']}.p{par_k[l['pg']]}"
        for k, (w, sa) in enumerate(l["words"]):
            if alphabet in EVA_ALPHABETS:
                w = w.lower()
            if illegible == "strip":
                w = w.replace("?", "")
                if not w:
                    continue          # a word that was only '?' (the HF source drops it too)
            recs.append({
                "w": w, "gl": w, "pg": l["pg"], "ln": l["ln"], "li": k == 0, "lf": k == len(l["words"]) - 1,
                "pi": bool(para_start and k == 0), "brk": False,
                "cu": hdr.get("L"), "hd": hdr.get("H"), "se": SECTION_CODES.get(hdr.get("I")),
                "sa": sa, "lt": l["lt"], "loc": l["loc"],
                "par": cur_par.get(l["pg"]) if l["lt"] == "paragraph" else None, "ok": _ok(w, alphabet),
                "tr": tid, "wid": f"{l['ln']}.{k + 1}",
            })
    return recs


def _lib10_records():
    L = paths.ensure_lib10()
    out = []
    for t in L.load_corpus("voynich_raw", version="10b"):
        t = dict(t)
        t["gl"] = t["w"]
        t["tr"] = "lib10"
        t.pop("rc", None)
        out.append(t)
    return out


def _view(recs, view):
    """lib10 view rule: keep a subset, flag brk where a dropped record sat between two kept ones on the
    same page, recompute li/lf over the kept tokens of each line."""
    if view == "raw":
        keep = lambda t: True  # noqa: E731
    elif view == "all":
        keep = lambda t: t["ok"]  # noqa: E731
    elif view == "running":
        keep = lambda t: t["ok"] and t["lt"] == "paragraph"  # noqa: E731
    else:
        raise ValueError(f"view must be one of {VIEWS}")
    out, pending, prev_pg = [], False, None
    for t in recs:
        if not keep(t):
            pending = True
            continue
        t2 = dict(t)
        t2["brk"] = bool(pending and prev_pg == t["pg"])
        pending, prev_pg = False, t["pg"]
        out.append(t2)
    _recompute_edges(out)
    return out


def _recompute_edges(toks):
    i, n = 0, len(toks)
    while i < n:
        j = i
        while j + 1 < n and toks[j + 1]["ln"] == toks[i]["ln"]:
            j += 1
        for k in range(i, j + 1):
            toks[k]["li"], toks[k]["lf"] = k == i, k == j
        i = j + 1


def _merge_spaces(toks):
    out, i, n = [], 0, len(toks)
    while i < n:
        t = dict(toks[i])
        j = i
        while (toks[j].get("sa") == "uncertain" and j + 1 < n and toks[j + 1]["ln"] == t["ln"]
               and not toks[j + 1].get("brk")):
            j += 1
            t["w"] += toks[j]["w"]
            t["gl"] += toks[j]["gl"]
        if j > i:
            t["lf"] = toks[j]["lf"]
            t["sa"] = toks[j].get("sa")
        out.append(t)
        i = j + 1
    return out


@functools.lru_cache(maxsize=None)
def _cached(tid, illegible="drop"):
    if illegible not in ILLEGIBLE:
        raise ValueError(f"illegible must be one of {ILLEGIBLE}")
    return tuple(_lib10_records() if tid == "lib10" else _raw_records(tid, illegible))


def load(tid, view="running", carving="glyph", spaces="split", illegible="drop"):
    """Token list (fresh dict copies) for one transcription, view, glyph carving and space policy.
    illegible="drop": a word containing '?' is ok=False (left out of "all"/"running");
    illegible="strip": the '?' characters are deleted first (what the HF source of lib10 did).
    Raises carvings.NotApplicable when the carving is EVA-specific and the alphabet is not EVA."""
    if tid not in TRANSCRIPTIONS:
        raise KeyError(f"unknown transcription {tid!r}; known: {sorted(TRANSCRIPTIONS)}")
    if spaces not in SPACES:
        raise ValueError(f"spaces must be one of {SPACES}")
    alphabet = alphabet_of(tid)
    C.check_applicable(carving, alphabet)
    toks = _view([dict(t) for t in _cached(tid, illegible)], view)
    if spaces == "merge":
        toks = _merge_spaces(toks)
    for t in toks:
        t["u"] = C.carve(t["gl"], carving, alphabet) if t["ok"] else None
        if t["ok"]:
            t["w"] = t["gl"]
    return toks


def page_meta(tid):
    """{pg: (cu, hd, se)} from the file's page headers (lib10: the majority value on the page)."""
    if tid == "lib10":
        c = collections.defaultdict(collections.Counter)
        for t in _cached("lib10"):
            c[t["pg"]][(t["cu"], t["hd"], t["se"])] += 1
        return {p: v.most_common(1)[0][0] for p, v in c.items()}
    P = parse_file(tid)
    pgs = {l["pg"] for l in P["lines"]}
    return {p: (P["pages"].get(p, {}).get("L"), P["pages"].get(p, {}).get("H"),
                SECTION_CODES.get(P["pages"].get(p, {}).get("I"))) for p in pgs}


def coverage_report(tids=None):
    """Alignment of each transcription against lib10 corpus 10b (the reference).

    Per transcription: pages / lines / word records / running tokens; share of the reference's pages and
    lines (by locus) present; share of its own lines that the reference has; of the shared lines, the share
    with the same number of word records (split spaces) and, for EVA files, the share of identical words
    on those lines; page-level agreement of Currier language, hand and section with the reference; the
    number of paragraph starts and where they came from."""
    tids = tids or [t for t in available() if t != "lib10"]
    ref = _cached("lib10")
    ref_lines = collections.OrderedDict()
    for t in ref:
        ref_lines.setdefault(t["ln"], []).append(t["w"])
    ref_pages = {t["pg"] for t in ref}
    ref_meta = page_meta("lib10")
    out = {"reference": {"id": "lib10", "pages": len(ref_pages), "lines": len(ref_lines), "records": len(ref),
                         "running_tokens": len(load("lib10", "running", "glyph")),
                         "pi_running": sum(t["pi"] for t in load("lib10", "running", "glyph"))},
           "transcriptions": {}}
    for tid in tids:
        recs = _cached(tid)
        lines = collections.OrderedDict()
        for t in recs:
            lines.setdefault(t["ln"], []).append(t["w"])
        pages = {t["pg"] for t in recs}
        shared = [ln for ln in lines if ln in ref_lines]
        same_n = [ln for ln in shared if len(lines[ln]) == len(ref_lines[ln])]
        row = {
            "file": TRANSCRIPTIONS[tid][0], "alphabet": alphabet_of(tid),
            "pages": len(pages), "lines": len(lines), "records": len(recs),
            "ok_records": sum(t["ok"] for t in recs),
            "running_tokens": len(load(tid, "running", "raw")),
            "pi_running": sum(t["pi"] for t in load(tid, "running", "raw")),
            "pi_source": "own <%> markers" if any(l["para"] for l in parse_file(tid)["lines"]) else "zl_locus",
            "ref_pages_covered": round(len(pages & ref_pages) / len(ref_pages), 4),
            "ref_lines_covered": round(len(shared) / len(ref_lines), 4),
            "own_lines_in_ref": round(len(shared) / max(len(lines), 1), 4),
            "shared_lines_same_word_count": round(len(same_n) / max(len(shared), 1), 4),
        }
        if alphabet_of(tid) in EVA_ALPHABETS:
            tot = eq = 0
            for ln in same_n:
                for a, b in zip(lines[ln], ref_lines[ln]):
                    tot += 1
                    eq += a == b
            row["shared_words_identical"] = round(eq / max(tot, 1), 4)
        meta = page_meta(tid)
        common = [p for p in meta if p in ref_meta]
        for i, name in enumerate(("currier", "hand", "section")):
            row[f"page_{name}_agrees"] = round(sum(meta[p][i] == ref_meta[p][i] for p in common) / max(len(common), 1), 4)
        out["transcriptions"][tid] = row
    return out


def coverage_markdown(rep):
    cols = [("pages", "pages"), ("lines", "lines"), ("running_tokens", "running tok"), ("pi_running", "par starts"),
            ("ref_pages_covered", "ref pages"), ("ref_lines_covered", "ref lines"), ("own_lines_in_ref", "own in ref"),
            ("shared_lines_same_word_count", "same n words"), ("shared_words_identical", "same words"),
            ("page_currier_agrees", "A/B agree"), ("page_hand_agrees", "hand agree"),
            ("page_section_agrees", "section agree")]
    head = "| id | alphabet | " + " | ".join(c[1] for c in cols) + " |"
    rows = [head, "|" + "---|" * (len(cols) + 2)]
    r = rep["reference"]
    rows.append(f"| lib10 (ref) | eva | {r['pages']} | {r['lines']} | {r['running_tokens']} | {r['pi_running']} |"
                + " 1 |" * 3 + " - |" * 5)
    for tid, row in rep["transcriptions"].items():
        cells = []
        for k, _ in cols:
            v = row.get(k, "-")
            cells.append(f"{v:.3f}" if isinstance(v, float) else str(v))
        rows.append(f"| {tid} | {row['alphabet']} | " + " | ".join(cells) + " |")
    return "\n".join(rows)
