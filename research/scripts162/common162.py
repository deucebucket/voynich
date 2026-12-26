#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 162 (Gemini Proposal U, Wave 5g) shared code.

Prereg: scripts162/PREREG162_PROPOSAL_U_RUNON_VERSE_REAL_LAYOUT.md

Parsers
  menota_text(path)    one Menota TEI file -> list of physical-line tokens (diplomatic level,
                       manuscript <lb ed="ms"/> / <pb/> / <cb/>, <p>, <lg>/<l>, <space/>)
  aberdeen_pages()     Aberdeen Bestiary transcription, backslash = manuscript line end
Record format (one record = one written line, or one verse-line for the lineated layout)
  {"src", "pg" (page/column group), "par" (paragraph or stanza id), "words": [[units]],
   "wid": [word ids; fragments of one word split by a line break share an id],
   "adj": True if this record physically continues the previous record (consecutive line,
          same column, same paragraph/stanza),
   "li": first token is a true line start, "lf": last token is a true line end,
   "gap": set of positions k (gap between token k-1 and k) with a horizontal <space/>}
Metrics (Arm 1, block level; all fixed before any Voynich number)
  CONT, JOIN, EDGE (primary) and CAD (verse cadence, PC only) -- see prereg section 3.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections, html, json, math, pathlib, re, sys, unicodedata
import xml.etree.ElementTree as ET
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN = main_root()
for sub in ("scripts10", "scripts51", "scripts80", "scripts82", "scripts86"):
    p = str(BASE / sub)
    if p not in sys.path:
        sys.path.append(p)
DATA = BASE / "data162"
RAW = DATA / "raw"
RES = BASE / "results162"
RES.mkdir(exist_ok=True)
TEI = "{http://www.tei-c.org/ns/1.0}"
ME = "{http://www.menota.org/ns/1.0}"
MEDIEVAL_MAX_YEAR = 1450


# ------------------------------------------------------------------ JSON
def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else round(float(o), 6)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    return o


def jdump(obj, path):
    with open(path, "w") as f:
        json.dump(clean(obj), f, indent=1, ensure_ascii=False)


# ------------------------------------------------------------------ letters
KEEP_SPECIAL = {"THORN": "þ", "ETH": "ð", "AE": "æ", "O WITH STROKE": "ø"}
_NORM_CACHE = {}


def norm_char(ch):
    """Map one character to a lowercase base letter string ('' = drop)."""
    v = _NORM_CACHE.get(ch)
    if v is not None:
        return v
    out = ""
    if "a" <= ch <= "z":
        out = ch
    elif "A" <= ch <= "Z":
        out = ch.lower()
    else:
        try:
            name = unicodedata.name(ch)
        except ValueError:
            name = ""
        if unicodedata.category(ch).startswith("M"):
            out = ""
        else:
            m = re.match(r"LATIN (?:SMALL|CAPITAL) LETTER (.+)$|LATIN LETTER SMALL CAPITAL (.+)$", name)
            if m:
                rest = m.group(1) or m.group(2)
                hit = None
                for k, v2 in KEEP_SPECIAL.items():
                    if rest == k or rest.startswith(k + " WITH") or rest.startswith(k + " "):
                        if k == "AE" and not (rest == "AE" or rest.startswith("AE WITH")):
                            continue
                        hit = v2
                        break
                if hit:
                    out = hit
                else:
                    base = rest.split(" WITH ")[0]
                    base = re.sub(r"^(DOTLESS|LONG|INSULAR|ROUND|SMALL|TURNED|REVERSED|OPEN|CLOSED|BROKEN|"
                                  r"VISIGOTHIC|INSULAR|MIDDLE-WELSH|MEDIEVAL|SIDEWAYS|DOTTED|BARRED)\s+", "", base)
                    base = base.split(" ")[0]
                    if re.fullmatch(r"[A-Z]{1,2}", base):
                        out = base.lower()
                    elif base == "ROTUNDA":
                        out = rest.split(" ")[0].lower() if len(rest.split(" ")[0]) == 1 else ""
            if not out:
                d = unicodedata.normalize("NFD", ch)
                if d and "a" <= d[0].lower() <= "z" and d[0].isalpha():
                    out = d[0].lower()
    _NORM_CACHE[ch] = out
    return out


def norm_word(s):
    return "".join(norm_char(c) for c in s)


# ------------------------------------------------------------------ Menota
def entity_map():
    txt = (RAW / "menota-entities.txt").read_text(encoding="utf-8", errors="replace")
    ent = {}
    for name, val in re.findall(r'<!ENTITY\s+(\w+)\s+"([^"]*)"', txt):
        ent[name] = re.sub(r"&#x([0-9A-Fa-f]+);", lambda m: chr(int(m.group(1), 16)), val)
    return ent


_ENT = None


def _load(path):
    global _ENT
    if _ENT is None:
        _ENT = entity_map()
    s = pathlib.Path(path).read_text(encoding="utf-8")
    local = {n: re.sub(r"&#x([0-9A-Fa-f]+);", lambda m: chr(int(m.group(1), 16)), v)
             for n, v in re.findall(r'<!ENTITY\s+(\w+)\s+"([^"]*)"', s.split("]>")[0] if "<!DOCTYPE" in s else "")}
    s = re.sub(r"<!DOCTYPE.*?\]>", "", s, count=1, flags=re.S)
    s = re.sub(r"<\?.*?\?>", "", s)
    unknown = collections.Counter()

    def resolve(v, depth=0):
        if "&" not in v or depth > 5:
            return v
        return resolve(re.sub(r"&([A-Za-z][A-Za-z0-9]*);",
                              lambda mm: local.get(mm.group(1), _ENT.get(mm.group(1), "")), v), depth + 1)
    local = {k: resolve(v) for k, v in local.items()}

    def rep(m):
        n = m.group(1)
        if n in ("amp", "lt", "gt", "quot", "apos"):
            return m.group(0)
        if n in local:
            return local[n]
        if n in _ENT:
            v = resolve(_ENT[n])
            return {"&": "&amp;", "<": "&lt;", ">": "&gt;"}.get(v, v)
        unknown[n] += 1
        return ""
    s = re.sub(r"&([A-Za-z][A-Za-z0-9]*);", rep, s)
    return ET.fromstring(s), unknown


def header_info(root):
    hdr = root.find(TEI + "teiHeader")
    od = hdr.find(".//" + TEI + "origDate") if hdr is not None else None
    years = []
    if od is not None:
        for a in ("notAfter", "notBefore"):
            if od.get(a):
                years.append(int(re.findall(r"\d{4}", od.get(a))[0]))
        years += [int(y) for y in re.findall(r"\d{4}", "".join(od.itertext()))]
    htxt = ET.tostring(hdr, encoding="unicode") if hdr is not None else ""
    return {"year_max": max(years) if years else None, "year_min": min(years) if years else None,
            "cc_by_sa_4": "creativecommons.org/licenses/by-sa/4.0" in htxt}


def _is_ms(el):
    ed = el.get("ed")
    return ed is None or ed == "ms"


def menota_text(path):
    """Walk the <body> in document order.  Returns (tokens, info).  token: dict
    txt (normalised letters), wid, line (physical line index), pb, cb, p, lg, l, space_before."""
    root, unknown = _load(path)
    info = header_info(root)
    info["unknown_entities"] = sum(unknown.values())
    body = root.find(".//" + TEI + "body")
    st = {"line": 0, "pb": None, "cb": None, "space": None, "wid": 0, "p": 0, "lg": None, "l": None, "plast": None}
    ctx = {"p": None, "lg": None, "l": None}
    toks = []
    cnt = collections.Counter()

    def milestone(el):
        tag = el.tag.replace(TEI, "")
        if tag == "lb" and _is_ms(el):
            st["line"] += 1
            cnt["lb"] += 1
        elif tag == "pb" and _is_ms(el):
            st["pb"] = el.get("n")
            st["cb"] = None
            st["line"] += 1
            cnt["pb"] += 1
        elif tag == "cb" and _is_ms(el):
            st["cb"] = el.get("n")
            st["line"] += 1
            cnt["cb"] += 1

    def emit(chars, wid, frag):
        t = norm_word(re.sub(r"\s+", "", chars))
        toks.append({"txt": t, "wid": wid, "frag": frag, "line": st["line"], "pb": st["pb"], "cb": st["cb"],
                     "p": ctx["p"], "lg": ctx["lg"], "l": ctx["l"], "space_before": st["space"]})
        st["space"] = None

    def word(el):
        st["wid"] += 1
        wid = st["wid"]
        lev = el.find(ME + "dipl")
        if lev is None:
            lev = el.find(ME + "facs")
        if lev is None:
            lev = el
        buf, frag = [], [0]

        def walk(e, top=False):
            if not top:
                tag = e.tag.replace(TEI, "").replace(ME, "me:")
                if tag in ("note", "me:facs", "me:norm") and lev is el:
                    if tag == "note":
                        if e.tail:
                            buf.append(e.tail)
                        return
                if tag == "note":
                    if e.tail:
                        buf.append(e.tail)
                    return
                if tag in ("lb", "pb", "cb"):
                    if _is_ms(e):
                        if "".join(buf).strip():
                            emit("".join(buf), wid, frag[0])
                            frag[0] += 1
                        buf.clear()
                        milestone(e)
                    if e.tail:
                        buf.append(e.tail)
                    return
            if e.text:
                buf.append(e.text)
            for c in e:
                walk(c)
            if not top and e.tail:
                buf.append(e.tail)
        walk(lev, top=True)
        if "".join(buf).strip():
            emit("".join(buf), wid, frag[0])
        cnt["w"] += 1

    def walk(e):
        tag = e.tag.replace(TEI, "").replace(ME, "me:")
        if tag in ("note", "teiHeader", "me:norm"):
            return
        if tag in ("head", "fw"):
            # headings / running heads: keep the manuscript milestones, drop the words, and
            # break physical contiguity (a heading line is never a text line of the record set)
            for m in e.iter():
                mt = m.tag.replace(TEI, "")
                if m is not e and mt in ("lb", "pb", "cb"):
                    milestone(m)
            st["line"] += 1
            return
        if tag in ("lb", "pb", "cb"):
            milestone(e)
            return
        if tag == "space":
            dim, unit = e.get("dim"), (e.get("unit") or "")
            vertical = dim == "vertical" or unit.startswith("line") or unit == "page"
            st["space"] = "hole" if e.get("rend") == "hole" else ("vertical" if vertical else "h")
            cnt["space_" + st["space"]] += 1
            return
        if tag == "w":
            word(e)
            return
        saved = dict(ctx)
        if tag == "p":
            st["p"] += 1
            ctx["p"] = st["p"]
            cnt["p"] += 1
        elif tag == "lg":
            st["lg"] = (st["lg"] or 0) + 1
            ctx["lg"] = st["lg"]
            cnt["lg"] += 1
        elif tag == "l":
            st["l"] = (st["l"] or 0) + 1
            ctx["l"] = st["l"]
            cnt["l"] += 1
        for c in e:
            walk(c)
        ctx.update(saved)

    walk(body)
    info["counts"] = dict(cnt)
    return toks, info


def physical_lines(toks):
    """Group tokens into physical lines; drop empty tokens but remember the break."""
    lines = collections.OrderedDict()
    for t in toks:
        lines.setdefault(t["line"], []).append(t)
    out = []
    prev_key = None
    for ln, ts in lines.items():
        out.append({"line": ln, "pb": ts[0]["pb"], "cb": ts[0]["cb"], "toks": ts})
    return out


# ------------------------------------------------------------------ record builders (Menota)
def _rec(src, pg, par, ts, adj, li, lf):
    words, wid, gap, k = [], [], set(), 0
    brk_any = False
    for t in ts:
        if not t["txt"]:
            brk_any = True
            continue
        if t["space_before"] == "h" and k > 0:
            gap.add(k)
        words.append(list(t["txt"]))
        wid.append(t["wid"])
        k += 1
    return {"src": src, "pg": pg, "par": par, "words": words, "wid": wid, "adj": adj, "li": li, "lf": lf,
            "gap": sorted(gap), "drop_inside": brk_any}


def menota_records(src, toks):
    """Three layouts from one Menota text.
    runon_verse: per physical line, the tokens of one stanza (lg); adj if previous record is the same
                 stanza on the previous physical line of the same column.
    prose:       per physical line with no verse token and one paragraph; adj if previous physical
                 line in the same column is a kept prose line of the same paragraph.
    lineated:    per verse line <l> (fragments re-joined into whole words); adj inside the stanza."""
    lines = physical_lines(toks)
    rv, pr, lv = [], [], []
    prev_rv = {}
    prev_line = None
    prev_pr = None
    for L_ in lines:
        ts = L_["toks"]
        col = f"{src}|{L_['pb']}|{L_['cb']}"
        contiguous = prev_line is not None and prev_line["line"] == L_["line"] - 1 and \
            prev_line["pb"] == L_["pb"] and prev_line["cb"] == L_["cb"]
        # verse segments
        segs = collections.OrderedDict()
        for t in ts:
            if t["lg"] is not None:
                segs.setdefault(t["lg"], []).append(t)
        for lg, st_ in segs.items():
            li = ts[0] is st_[0]
            lf = ts[-1] is st_[-1]
            pv = prev_rv.get(lg)
            adj = bool(pv is not None and pv[0] == L_["line"] - 1 and contiguous and pv[1])
            r = _rec(src, col, f"{src}|lg{lg}", st_, adj, li, lf)
            if r["words"]:
                rv.append(r)
                prev_rv[lg] = (L_["line"], lf)
        # prose lines
        if not segs and ts:
            ps = {t["p"] for t in ts}
            if len(ps) == 1 and None not in ps:
                par = f"{src}|p{ts[0]['p']}"
                adj = bool(contiguous and prev_pr is not None and prev_pr["line"] == L_["line"] - 1
                           and prev_pr["par"] == par)
                r = _rec(src, col, par, ts, adj, True, True)
                r["par_start_here"] = bool(prev_line is not None and contiguous and prev_pr is not None
                                           and prev_pr["line"] == L_["line"] - 1 and prev_pr["par"] != par)
                if r["words"]:
                    pr.append(r)
                    prev_pr = {"line": L_["line"], "par": par}
                else:
                    prev_pr = None
            else:
                prev_pr = None
        else:
            prev_pr = None
        prev_line = L_
    # lineated: whole words per <l>
    byl = collections.OrderedDict()
    for t in toks:
        if t["l"] is not None and t["lg"] is not None:
            byl.setdefault((t["lg"], t["l"]), []).append(t)
    prev = None
    for (lg, l), ts in byl.items():
        wmap = collections.OrderedDict()
        for t in ts:
            wmap.setdefault(t["wid"], []).append(t["txt"])
        words = ["".join(v) for v in wmap.values()]
        words = [list(w) for w in words if w]
        if not words:
            prev = None
            continue
        pg = f"{src}|{ts[0]['pb']}|{ts[0]['cb']}"
        adj = prev is not None and prev == lg
        lv.append({"src": src, "pg": pg, "par": f"{src}|lg{lg}", "words": words, "wid": list(range(len(words))),
                   "adj": adj, "li": True, "lf": True, "gap": [], "drop_inside": False})
        prev = lg
    return rv, pr, lv


# ------------------------------------------------------------------ Aberdeen
def aberdeen_pages():
    d = RAW / "aberdeen"
    log = json.loads((d / "fetch_aberdeen.json").read_text())
    pages = []
    for f in log["files"]:
        s = (d / f"{f}.html").read_text(encoding="utf-8", errors="replace")
        m = re.search(r'<div class="transcription">(.*?)</div>', s, re.S)
        if not m:
            continue
        t = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))
        t = re.sub(r"^\s*Transcription\s*", "", t)
        pages.append((f, t))
    return pages


def aberdeen_records():
    out = []
    wid = 0
    for f, t in aberdeen_pages():
        t = re.sub(r"\[[^\]]*\]", " ", t)          # editorial notes [A: ...]
        if "\\" not in t:
            continue
        parts = t.split("\\")
        if not parts[-1].strip():
            parts = parts[:-1]
        prev_split = False
        recs = []
        for j, ln in enumerate(parts):
            starts_mid = j > 0 and not re.match(r"\s", ln) and not re.search(r"\s$", parts[j - 1])
            raw = ln.split()
            words, wids = [], []
            for k, w in enumerate(raw):
                x = re.sub(r"[^a-z]", "", w.lower().replace("v", "u").replace("j", "i"))
                if not x:
                    continue
                if k == 0 and starts_mid and recs and recs[-1]["wid"]:
                    wids.append(recs[-1]["wid"][-1])
                else:
                    wid += 1
                    wids.append(wid)
                words.append(list(x))
            if not words:
                recs.append({"src": "aberdeen", "pg": f"ab|{f}", "par": f"ab|{f}", "words": [], "wid": [],
                             "adj": False, "li": True, "lf": True, "gap": [], "drop_inside": False})
                continue
            recs.append({"src": "aberdeen", "pg": f"ab|{f}", "par": f"ab|{f}", "words": words, "wid": wids,
                         "adj": j > 0 and bool(recs) and bool(recs[-1]["words"]), "li": True, "lf": True,
                         "gap": [], "drop_inside": False})
        out += [r for r in recs if r["words"]]
    return out


# ------------------------------------------------------------------ Voynich / data10 records
def load_L():
    import lib10 as L
    if not (BASE / "data10" / "corpora10b.json").exists():
        L.CORPORA_FILES["10b"] = MAIN / "data10" / "corpora10b.json"
        L.CORPORA_FILE = MAIN / "data10" / "corpora10.json"
        L.CORPORA_FILES[None] = L.CORPORA_FILE
        L.CORPORA_FILES["10"] = L.CORPORA_FILE
    return L


def tokens_to_records(toks, src, use_natural=False, keep=None):
    """lib10 tokens -> records.  One record per line id; adj = same page, same paragraph (Voynich par /
    control pi) and consecutive line; tokens with brk start a new record segment flag (pair skipped)."""
    by = collections.OrderedDict()
    for t in toks:
        if keep and not keep(t):
            continue
        if t.get("lt", "paragraph") != "paragraph" or not t.get("u"):
            continue
        by.setdefault(t["ln"], []).append(t)
    out, prev, par_ctr = [], None, 0
    for ln, ts in by.items():
        pg = ts[0]["pg"]
        if "par" in ts[0] and ts[0].get("par"):
            par = ts[0]["par"]
        else:
            if ts[0].get("pi") or prev is None or prev["pg"] != pg:
                par_ctr += 1
            par = f"{src}|{pg}|{par_ctr}"
        adj = prev is not None and prev["pg"] == pg and prev["par"] == par
        brkpos = [k for k, t in enumerate(ts) if k > 0 and t.get("brk")]
        out.append({"src": src, "pg": f"{src}|{pg}", "par": par, "words": [list(t["u"]) for t in ts],
                    "wid": list(range(len(ts))), "adj": adj, "li": True, "lf": True, "gap": [],
                    "brkpos": brkpos, "cu": ts[0].get("cu"), "drop_inside": bool(brkpos),
                    "ln": ln, "pi": bool(ts[0].get("pi"))})
        prev = {"pg": pg, "par": par}
    return out


# ------------------------------------------------------------------ blocks
def make_blocks(recs, B):
    """Cut records (document order) into consecutive blocks holding >= B break pairs each.
    The tail (< B) is merged into the last block."""
    blocks, cur, nb = [], [], 0
    for i, r in enumerate(recs):
        if r["adj"] and cur and cur[-1] == i - 1:
            nb += 1
        cur.append(i)
        if nb >= B:
            blocks.append(cur)
            cur, nb = [], 0
    if cur:
        if blocks and nb < B:
            blocks[-1] += cur
        else:
            blocks.append(cur)
    return blocks


def pairs_of(recs, idx):
    """(wl, br): wl = within-record adjacent token pairs ((rec, k-1), (rec, k)) skipping brk positions;
    br = ((rec_prev, last), (rec, 0)) for adj records consecutive in idx."""
    s = set(idx)
    wl, br = [], []
    for i in idx:
        r = recs[i]
        bp = set(r.get("brkpos", []))
        for k in range(1, len(r["words"])):
            if k in bp:
                continue
            wl.append(((i, k - 1), (i, k)))
        if r["adj"] and (i - 1) in s and recs[i - 1]["words"]:
            br.append(((i - 1, len(recs[i - 1]["words"]) - 1), (i, 0)))
    return wl, br


def start_ok(recs, i):
    """EDGE start: a true line start on a line that continues its paragraph / stanza."""
    return bool(recs[i]["li"] and recs[i]["adj"])


def end_ok(recs, i):
    """EDGE end: a true line end on a line followed by a continuation line."""
    return bool(recs[i]["lf"] and i + 1 < len(recs) and recs[i + 1]["adj"])


class Model:
    """Training statistics from a record set (leave-block-out)."""

    def __init__(self, recs, idx):
        self.C = collections.defaultdict(collections.Counter)
        self.G = collections.Counter()
        self.lex = set()
        self.I, self.F, self.Ms, self.Me = (collections.Counter() for _ in range(4))
        wl, _ = pairs_of(recs, idx)
        for (a, b) in wl:
            f = recs[a[0]]["words"][a[1]][-1]
            g = recs[b[0]]["words"][b[1]][0]
            self.C[f][g] += 1
            self.G[g] += 1
        for i in idx:
            w = recs[i]["words"]
            n = len(w)
            for k in range(1, n - 1):
                self.lex.add(tuple(w[k]))
                self.Ms[w[k][0]] += 1
                self.Me[w[k][-1]] += 1
            if n >= 2:
                if start_ok(recs, i):
                    self.I[w[0][0]] += 1
                if end_ok(recs, i):
                    self.F[w[-1][-1]] += 1
        # space-blind unit bigram over each written line (within-word and across-word transitions)
        self.SB = collections.defaultdict(collections.Counter)
        self.U = collections.Counter()
        for i in idx:
            r = recs[i]
            bp = set(r.get("brkpos", []))
            prev = None
            for k, w in enumerate(r["words"]):
                if k in bp:
                    prev = None
                for u in w:
                    if prev is not None:
                        self.SB[prev][u] += 1
                    self.U[u] += 1
                    prev = u
        self.NU = sum(self.U.values())
        self.VU = max(1, len(self.U))
        self.SBn = {f: sum(c.values()) for f, c in self.SB.items()}
        self.NG = sum(self.G.values())
        self.V = max(1, len(set(self.G) | {u for c in self.C.values() for u in c}))
        self.Cn = {f: sum(c.values()) for f, c in self.C.items()}
        self.nI, self.nF, self.nMs, self.nMe = (sum(c.values()) for c in (self.I, self.F, self.Ms, self.Me))
        self.Vs = max(1, len(set(self.I) | set(self.Ms)))
        self.Ve = max(1, len(set(self.F) | set(self.Me)))

    def pg(self, g):
        return (self.G.get(g, 0) + 0.5) / (self.NG + 0.5 * self.V)

    def gain(self, f, g, alpha=2.0):
        p0 = self.pg(g)
        c = self.C.get(f)
        n = self.Cn.get(f, 0)
        p1 = ((c.get(g, 0) if c else 0) + alpha * p0) / (n + alpha)
        return math.log2(p1 / p0)

    def sb_gain(self, f, g, alpha=2.0):
        """Addendum A CONT model: log2 P_sb(g | f) - log2 P(g), space-blind unit bigram."""
        p0 = (self.U.get(g, 0) + 0.5) / (self.NU + 0.5 * self.VU)
        c = self.SB.get(f)
        n = self.SBn.get(f, 0)
        p1 = ((c.get(g, 0) if c else 0) + alpha * p0) / (n + alpha)
        return math.log2(p1 / p0)

    def edge_score(self, kind, u):
        if kind == "s":
            pe = (self.I.get(u, 0) + 0.5) / (self.nI + 0.5 * self.Vs)
            pm = (self.Ms.get(u, 0) + 0.5) / (self.nMs + 0.5 * self.Vs)
        else:
            pe = (self.F.get(u, 0) + 0.5) / (self.nF + 0.5 * self.Ve)
            pm = (self.Me.get(u, 0) + 0.5) / (self.nMe + 0.5 * self.Ve)
        return math.log2(pe / pm)


def _w(recs, p):
    return recs[p[0]]["words"][p[1]]


def block_metrics(recs, idx, model, rng, n_null=30, lags=(1, 2, 3, 4)):
    """Primary CONT, JOIN, EDGE and PC metric CAD for one block (prereg section 3)."""
    wl, br = pairs_of(recs, idx)
    out = {"n_wl": len(wl), "n_br": len(br), "n_rec": len(idx)}
    if len(br) < 10 or len(wl) < 30:
        return out
    gw = np.array([model.gain(_w(recs, a)[-1], _w(recs, b)[0]) for a, b in wl])
    gb = np.array([model.gain(_w(recs, a)[-1], _w(recs, b)[0]) for a, b in br])
    out["gain_wl"] = float(gw.mean())
    out["gain_br"] = float(gb.mean())
    out["CONT_ratio_prereg"] = float(gb.mean() / gw.mean()) if gw.mean() > 0 else float("nan")
    # Addendum A: CONT = coupling excess (bits) of break pairs under the space-blind unit bigram,
    # observed minus the mean of 30 within-block partner permutations
    fa = [_w(recs, a)[-1] for a, _ in br]
    gbv = [_w(recs, b)[0] for _, b in br]
    so = np.mean([model.sb_gain(f, g) for f, g in zip(fa, gbv)])
    sn = []
    for _ in range(n_null):
        perm = rng.permutation(len(gbv))
        sn.append(np.mean([model.sb_gain(fa[i], gbv[j]) for i, j in enumerate(perm)]))
    out["CONT"] = float(so - np.mean(sn))
    out["CONT_z"] = float((so - np.mean(sn)) / max(np.std(sn, ddof=1), 1e-9))
    wa = [_w(recs, a)[-1] for a, _ in wl]
    wb = [_w(recs, b)[0] for _, b in wl]
    wo = np.mean([model.sb_gain(f, g) for f, g in zip(wa, wb)])
    perm = rng.permutation(len(wb))
    out["CONT_wl_ref"] = float(wo - np.mean([model.sb_gain(wa[i], wb[j]) for i, j in enumerate(perm)]))
    # JOIN
    A = [tuple(_w(recs, a)) for a, _ in br]
    Bw = [tuple(_w(recs, b)) for _, b in br]
    obs = np.mean([(x + y) in model.lex for x, y in zip(A, Bw)])
    nulls = []
    for _ in range(n_null):
        perm = rng.permutation(len(Bw))
        nulls.append(np.mean([(A[i] + Bw[j]) in model.lex for i, j in enumerate(perm)]))
    nulls = np.array(nulls)
    sd = max(float(nulls.std(ddof=1)), 1.0 / len(br))
    out["JOIN_obs"] = float(obs)
    out["JOIN_null"] = float(nulls.mean())
    out["JOIN"] = float(obs - nulls.mean())
    out["JOIN_z"] = float((obs - nulls.mean()) / sd)
    # EDGE
    s_, e_ = [], []
    for i in idx:
        r = recs[i]
        if len(r["words"]) < 2:
            continue
        if start_ok(recs, i):
            s_.append(model.edge_score("s", r["words"][0][0]))
        if end_ok(recs, i):
            e_.append(model.edge_score("e", r["words"][-1][-1]))
    out["EDGE"] = float((np.mean(s_) if s_ else 0.0) + (np.mean(e_) if e_ else 0.0))
    out["EDGE_s"] = float(np.mean(s_)) if s_ else None
    out["EDGE_e"] = float(np.mean(e_)) if e_ else None
    # CAD: first-unit repetition at lags 1..4 along the stream (inside records and across adj breaks)
    stream, cont = [], []
    for i in idx:
        r = recs[i]
        joined = bool(r["adj"] and stream and (i - 1) in set(idx))
        for k, w in enumerate(r["words"]):
            stream.append(w[0])
            cont.append(not (k == 0 and not joined))
    first = np.array([hash(u) for u in stream])
    seg = np.cumsum(~np.array(cont))

    def rate(arr):
        hits = tot = 0
        for d in lags:
            ok = seg[d:] == seg[:-d]
            hits += int(np.sum((arr[d:] == arr[:-d]) & ok))
            tot += int(ok.sum())
        return hits / tot if tot else float("nan")
    o = rate(first)
    nl = []
    for _ in range(n_null):
        nl.append(rate(rng.permutation(first)))
    out["CAD"] = float(o / np.mean(nl)) if np.mean(nl) > 0 else float("nan")
    return out


def corpus_blocks(recs, B, seed, n_null=30):
    """Leave-block-out metrics for every block of one corpus."""
    blocks = make_blocks(recs, B)
    rng = np.random.default_rng(seed)
    res = []
    allidx = list(range(len(recs)))
    for bi, idx in enumerate(blocks):
        s = set(idx)
        train = [i for i in allidx if i not in s]
        m = Model(recs, train)
        r = block_metrics(recs, idx, m, rng, n_null=n_null)
        r["block"] = bi
        res.append(r)
    return res


# ------------------------------------------------------------------ shuffles
def shuffle_tokens_within_page(recs, rng):
    """Token positions shuffled within each page group; record lengths and flags kept."""
    out = [dict(r) for r in recs]
    bypg = collections.defaultdict(list)
    for i, r in enumerate(recs):
        bypg[r["pg"]].append(i)
    for pg, idx in bypg.items():
        pool = [w for i in idx for w in recs[i]["words"]]
        perm = rng.permutation(len(pool))
        pool = [pool[j] for j in perm]
        p = 0
        for i in idx:
            n = len(recs[i]["words"])
            out[i] = dict(recs[i], words=pool[p:p + n], brkpos=[])
            p += n
    return out


def shuffle_lines_within_page(recs, rng):
    """Record order permuted within each page group; adjacency flags stay with the positions."""
    out = [dict(r) for r in recs]
    bypg = collections.defaultdict(list)
    for i, r in enumerate(recs):
        bypg[r["pg"]].append(i)
    for pg, idx in bypg.items():
        perm = rng.permutation(len(idx))
        for pos, j in zip(idx, perm):
            src = recs[idx[j]]
            out[pos] = dict(src, adj=recs[pos]["adj"], li=src["li"], lf=src["lf"])
    return out


# ------------------------------------------------------------------ tests
def perm_test(a, b, n_perm, rng):
    """Two-sided permutation p for difference of means; z of mean(b) against the a distribution."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if len(a) < 3 or len(b) < 2:
        return {"n_a": len(a), "n_b": len(b), "p": 1.0, "z": float("nan")}
    obs = b.mean() - a.mean()
    pool = np.concatenate([a, b])
    cnt = 0
    for _ in range(n_perm):
        p = rng.permutation(len(pool))
        d = pool[p[len(a):]].mean() - pool[p[:len(a)]].mean()
        cnt += abs(d) >= abs(obs) - 1e-12
    sd = a.std(ddof=1)
    return {"n_a": len(a), "n_b": len(b), "mean_a": float(a.mean()), "sd_a": float(sd), "mean_b": float(b.mean()),
            "diff": float(obs), "z": float(obs / sd) if sd > 0 else float("nan"), "p": (cnt + 1) / (n_perm + 1)}


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for r, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - r)))
        out[k] = run
    return out
