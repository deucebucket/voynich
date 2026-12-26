#!/usr/bin/env python3
"""Round 20: build the genre-control corpora from data20/raw/ (downloaded texts, see data20/SOURCES.md).

Each genre is laid out two ways, as lib10 does for the round-10 controls:
  natural  - pg = piece (psalm / hymn / charm / litany), ln = text line (verse), pi = first line of a stanza or piece
  pseudo   - the same word stream laid on the voynich_running page/line skeleton (lib10.apply_skeleton,
             pages shuffled with a fixed seed), truncated to the text length
Output: data20/genres20.json  {genre: {"tokens_natural": [...], "tokens_pseudo": [...], "meta": {...}}}
Word normalisation: lowercase, NFKD accent strip, ae/oe ligatures expanded, letters a-z only.
Nothing here assigns meaning to any word.
"""
import sys, re, json, html, pathlib, unicodedata
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RAW = BASE / "data20" / "raw"
OUT = BASE / "data20" / "genres20.json"
SKEL_SEED = 20201120


def norm_words(line):
    s = line.lower().replace("æ", "ae").replace("œ", "oe").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.findall(r"[a-z]+", s)


def read(name):
    return (RAW / name).read_text(encoding="utf-8", errors="replace")


def strip_wiki(t):
    for _ in range(6):
        t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"\[\[(?:Kategorie|Category|Datei|File):[^\]]*\]\]", "", t)
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[https?://[^\s\]]+\s*([^\]]*)\]", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t).replace("'''", "").replace("''", "")


def poem_body(t):
    m = re.findall(r"<poem>(.*?)</poem>", t, flags=re.S)
    return "\n".join(m) if m else t


def blocks_of(text, lead_num=True):
    """text -> list of blocks (blank-line separated), each a list of word-lists (lines)."""
    out, cur = [], []
    for ln in text.split("\n"):
        ln = ln.strip()
        if lead_num:
            ln = re.sub(r"^\d+\.\s*", "", ln)
        ln = re.sub(r"^\d+\.\d+[A-Z]?\|\s*", "", ln)  # Migne page markers
        ln = re.sub(r"^[:*#]+\s*", "", ln)
        if re.search(r"(J\. P\. Migne|cc_id|Patrologia|^c$|^Auctor incertus$|^Litaniae [A-Za-z ]+$|^Nomina apostolorum)", ln):
            ln = ""
        if not ln:
            if cur:
                out.append(cur)
                cur = []
            continue
        w = norm_words(ln)
        if w:
            cur.append(w)
    if cur:
        out.append(cur)
    return out


def piece_wiki_la(name, drop_caps=False, drop_R=False):
    t = poem_body(strip_wiki(read(name)))
    if drop_R:
        t = re.sub(r"(?m)^\s*:?\s*[RV]\.\s*", "", t)
    lines = []
    for ln in t.split("\n"):
        if drop_caps and ln.strip() and ln.strip() == ln.strip().upper() and len(ln.strip()) > 3:
            ln = ""  # section heading
        lines.append(ln)
    return blocks_of("\n".join(lines))


def piece_ohg(name):
    t = read(name)
    body = poem_body(t)
    if body is t:  # no <poem>
        body = t.split("}}", 1)[-1]
    body = body.replace("{{idt}}", " ")
    body = re.sub(r"\{\{Zeile\|\d+\}\}", "", body)
    return blocks_of(strip_wiki(body))


def psalms():
    t = read("psalms_index.txt")
    out = []
    for ch in re.split(r"==Caput \d+==", t)[1:]:
        ch = re.sub(r"\{\{[^{}]*\}\}", "", ch)
        vs = [strip_wiki(v) for v in re.split(r"<sup>\d+</sup>", ch)]
        lines = [norm_words(v) for v in vs]
        lines = [w for w in lines if w]
        if lines:
            out.append([lines])  # one block per psalm
    return out  # list of pieces; piece = list of blocks


def piece_latinlib(name):
    t = read(name)
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</(p|div|h\d|li)>", "\n\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = t.split("HYMNI ET CANTICA", 1)[-1]
    drop = re.compile(r"(century|^\s*Latin Hymns|The Latin Library|mailto|Christian Latin|^\s*[A-Z][^a-z]*$)", re.I)
    lines = [ln for ln in t.split("\n") if not drop.search(ln)]
    return blocks_of("\n".join(lines))


def notker():
    t = strip_wiki(read("hym_notker.txt"))
    body = "\n".join(re.findall(r"<poem>(.*?)</poem>", read("hym_notker.txt"), flags=re.S))
    return blocks_of(strip_wiki(body))


def assemble(pieces, name, meta):
    """pieces -> natural tokens + pseudo tokens"""
    nat, k_line = [], 0
    for pi_, blocks in enumerate(pieces):
        pg = f"{name}{pi_ + 1:03d}"
        first_of_piece = True
        for b in blocks:
            for j, w in enumerate(b):
                k_line += 1
                for i, x in enumerate(w):
                    nat.append({"w": x, "u": list(x), "pg": pg, "ln": f"{pg}:{k_line}", "li": i == 0, "lf": i == len(w) - 1,
                                "pi": (i == 0 and j == 0), "brk": False, "cu": None, "hd": None, "se": None})
    v_run = L.load_corpus("voynich_running", version="10b")
    skel = L.shuffled_skeleton(L.skeleton_of(v_run), SKEL_SEED)
    recs = [{"w": t["w"], "u": t["u"]} for t in nat]
    pse = L.apply_skeleton(recs, skel)
    meta = dict(meta)
    meta.update({"tokens": len(nat), "types": len({t["w"] for t in nat}), "natural_lines": k_line, "natural_pages": len(pieces),
                 "pseudo_tokens": len(pse), "pseudo_pages": len({t["pg"] for t in pse}), "pseudo_lines": len({t["ln"] for t in pse})})
    return {"tokens_natural": nat, "tokens_pseudo": pse, "meta": meta}


def main():
    G = {}
    # (a) litanies
    lit_files = [("lit_sanctorum.txt", True), ("lit_arelatenses.txt", False), ("lit_carolinae.txt", False), ("lit_patribus.txt", False),
                 ("lit_byz.txt", False), ("lit_lauretanae.txt", False)]
    pieces = [piece_wiki_la(f, drop_caps=dc, drop_R=True) for f, dc in lit_files]
    G["litany_all"] = assemble(pieces, "lita", {"files": [f for f, _ in lit_files], "note": "mixed: Litaniae Sanctorum is the modern Roman form"})
    G["litany_early"] = assemble(pieces[1:4] + pieces[4:5], "litb", {"files": [f for f, _ in lit_files[1:5]], "note": "Arelatenses, Carolinae, constitutae a patribus, Byzuntinae (early medieval litanies)"})
    # (b) charms
    cf = [f"charm_ohg_{i}.txt" for i in range(1, 11) if i != 8]  # Merseburg (glued scribal lines) and no. 8 (table layout) excluded
    ch = [piece_ohg(f) for f in cf] + [piece_wiki_la("lorica.txt"), piece_wiki_la("lorica_patricius.txt")]
    ch = [p for p in ch if p]
    G["charms"] = assemble(ch, "chrm", {"files": cf + ["lorica.txt", "lorica_patricius.txt"], "note": "OHG/Low German charms plus two Latin loricae (breastplate invocations); tiny"})
    # (c) hymns and sequences
    hy = [piece_wiki_la(f"hym_amb_{n}.txt") for n in ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]]
    hy.append(notker())
    hy.append(piece_wiki_la("hym_hildegard.txt"))
    hy.append(piece_wiki_la("hym_stabat.txt"))
    hy = [p for p in hy if p]
    G["hymns_core"] = assemble(hy, "hymc", {"files": "Ambrose x12, Notker sequences, Hildegard, Stabat Mater (Blume); no Latin Library page", "note": "Latin only"})
    hy.append(piece_latinlib("ll_hymni.html"))
    hy = [p for p in hy if p]
    G["hymns"] = assemble(hy, "hymn", {"files": "Ambrose x12, Notker sequences, Hildegard, Stabat Mater (Blume), Latin Library hymni.html", "note": "the Latin Library page also carries an English lullaby refrain (by, lully)"})
    # (d) psalms
    ps = psalms()
    G["psalms"] = assemble(ps, "psal", {"files": ["psalms_index.txt"], "note": "Clementine Vulgate Liber Psalmorum, one line per verse"})
    for k, v in G.items():
        print(k, v["meta"])
    OUT.write_text(json.dumps(G))


if __name__ == "__main__":
    main()
